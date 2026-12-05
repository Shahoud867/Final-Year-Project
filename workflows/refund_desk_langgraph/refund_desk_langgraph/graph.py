"""Refund Desk built as a LangGraph graph (F13): the same five agents, wired by LangGraph instead of Granite's runner.

The nodes are named ``s1`` to ``s5`` and call the same step functions with the same prompts, so the Refund Desk's
checks apply unchanged and its recorded model answers replay offline. Two ways to run it:

* :func:`run_with_langgraph` executes the compiled graph with LangGraph and records the trace with
  :func:`granite_sdk.langgraph.trace_graph` (the runtime is ``langgraph``);
* :func:`build_workflow` gives a Granite workflow whose steps call the graph's nodes, which Granite can replay.

Lives in its own package because Refund Desk may import only ``granite_core`` (scripts/check_architecture.py).
"""

from __future__ import annotations

import dataclasses
from typing import Any, TypedDict

from granite_core.llm import LLMProvider
from granite_core.runner import StepContext, WorkflowDef
from granite_core.trace import TraceV1
from granite_sdk.langgraph import NodeInfo, trace_graph, workflow_from_graph
from refund_desk import steps
from refund_desk.definition import CHECKS, DEFAULT_MODEL
from refund_desk.store import RetailStore, default_store

WORKFLOW_KEY = "refund_desk_langgraph"
# step id -> (agent, kind, reads in Granite form, state keys written)
NODES: dict[str, tuple[str, str, tuple[str, ...], tuple[str, ...]]] = {
    "s1": ("Intake", "llm", ("task.message",), ("order_id", "item_names")),
    "s2": ("Order Lookup", "tool", ("s1.order_id",), ("user_id", "status", "payment_method", "items")),
    "s3": ("Policy", "code", ("s2.status", "s2.user_id", "s2.items", "s2.payment_method", "s1.item_names",
                              "task.email"), ("eligible", "reason", "items_to_refund", "refund_method")),
    "s4": ("Refund Calculator", "llm", ("s3.items_to_refund",), ("prices_used", "refund_amount")),
    "s5": ("Writer", "llm", ("s4.refund_amount", "s3.refund_method", "s3.eligible", "s3.reason"), ("message",)),
}


class RefundState(TypedDict, total=False):
    """The graph's shared state: the task fields, then each agent's outputs."""

    message: str
    email: str
    order_id: str
    item_names: list[str]
    user_id: str
    status: str
    payment_method: str
    items: list[dict[str, Any]]
    eligible: bool
    reason: str
    items_to_refund: list[dict[str, Any]]
    refund_method: str
    prices_used: list[float]
    refund_amount: float


def _node(step_id: str, fn: Any) -> Any:
    reads = NODES[step_id][2]

    # ``config`` stays unannotated: LangGraph injects the run's config only into a parameter it recognises by name.
    def node(state: dict[str, Any], config) -> dict[str, Any]:  # type: ignore[no-untyped-def]  # noqa: ANN001
        ctx: StepContext = config["configurable"]["granite"]
        inputs = {ref: state[ref.split(".", 1)[1]] for ref in reads if ref.split(".", 1)[1] in state}
        result: dict[str, Any] = fn(dataclasses.replace(ctx, inputs=inputs))
        if step_id == "s2":  # the lookup returns the order id again; the graph keeps the one Intake read
            result.pop("order_id", None)
        return result

    return node


def build_graph(store: RetailStore | None = None, model: str = DEFAULT_MODEL) -> Any:
    """The uncompiled LangGraph StateGraph: s1 -> s2 -> s3 -> s4 -> s5."""
    from langgraph.graph import END, START, StateGraph

    store = store or default_store()
    fns = {"s1": steps.intake(model), "s2": steps.order_lookup(store), "s3": steps.policy(store),
           "s4": steps.calculator(model), "s5": steps.writer(model)}
    graph = StateGraph(RefundState)
    for sid in NODES:
        graph.add_node(sid, _node(sid, fns[sid]))
    graph.add_edge(START, "s1")
    for a, b in zip(list(NODES), list(NODES)[1:], strict=False):
        graph.add_edge(a, b)
    graph.add_edge("s5", END)
    return graph


def _infos() -> dict[str, NodeInfo]:
    return {sid: NodeInfo(agent=a, kind=k, reads=tuple(r.split(".", 1)[1] for r in reads), writes=w)  # type: ignore[arg-type]
            for sid, (a, k, reads, w) in NODES.items()}


def run_with_langgraph(task: dict[str, Any], llm: LLMProvider | None, seed: int = 1,
                       store: RetailStore | None = None, model: str = DEFAULT_MODEL) -> TraceV1:
    """Execute the graph with LangGraph and return its Granite trace."""
    ctx = StepContext(task=task, outputs={}, inputs={}, llm=llm, seed=seed)
    return trace_graph(build_graph(store, model).compile(), task, WORKFLOW_KEY, _infos(), context=ctx)


def build_workflow(store: RetailStore | None = None, model: str = DEFAULT_MODEL) -> WorkflowDef:
    """The graph's nodes as a Granite workflow: same checks, replayable by Granite."""
    store = store or default_store()
    defn = workflow_from_graph(build_graph(store, model), list(NODES), WORKFLOW_KEY, "Refund Desk on LangGraph",
                               CHECKS, store.truth_functions, _infos(),
                               "The Refund Desk's five agents as a LangGraph graph, run under Granite.")
    defn.data_snapshot = store.version
    return defn
