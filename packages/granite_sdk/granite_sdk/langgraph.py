"""LangGraph adapter (F13): trace a LangGraph run, run its nodes under Granite for replay, and fork a checkpoint.

Three entry points:

* :func:`trace_graph` runs a compiled graph with LangGraph itself and records every node update as a Granite step.
  A node's inputs are the state keys it reads (declared, or else every key in the state) and its reads point at the
  node that last wrote each key, so attribution can walk the data flow.
* :func:`workflow_from_graph` turns the graph's nodes into a Granite :class:`WorkflowDef`. Granite's runner then
  executes, freezes and patches them like any workflow, which is what controlled replay (VR-1) needs. Linear graphs
  are fully supported; a graph with branches replays the path the recorded run took.
* :func:`fork_replay` is LangGraph's own checkpoint fork: take the checkpoint after a node, overwrite its output and
  let the graph run on from there. It is useful for checking a fix inside the user's own LangGraph setup.

A node that calls a model can receive Granite's step context through ``config["configurable"]["granite"]`` and ask
through it (``ctx.ask(LLMRequest(...))``); Granite then records each call and can replay it from a cassette.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from granite_core.checks import CheckDef
from granite_core.runner import StepContext, StepDef, WorkflowDef
from granite_core.trace import TASK, StepKind, TraceV1

from .tracer import Tracer

CONFIG_KEY = "granite"


@dataclass
class NodeInfo:
    """How a LangGraph node appears in Granite: agent name, kind and the state keys it reads."""

    agent: str
    kind: StepKind = "llm"
    reads: tuple[str, ...] | None = None  # None: every key present in the state when it runs
    writes: tuple[str, ...] = ()  # state keys the node sets, so later steps' reads can point at it


def _info(name: str, nodes: Mapping[str, NodeInfo] | None) -> NodeInfo:
    return (nodes or {}).get(name) or NodeInfo(agent=name)


def _refs(keys: list[str], writer: dict[str, str]) -> list[str]:
    return [f"{writer[k]}.{k}" if k in writer else f"{TASK}.{k}" for k in keys]


def trace_graph(graph: Any, task_input: dict[str, Any], workflow: str, nodes: Mapping[str, NodeInfo] | None = None,
                context: Any = None, config: dict[str, Any] | None = None) -> TraceV1:
    """Run ``graph`` (compiled) on ``task_input`` and return the Granite trace of what happened.

    ``context`` is passed to the nodes as ``config["configurable"]["granite"]`` (for example an object with ``ask``).
    Steps are named after the nodes; a node that runs again gets ``_2``, ``_3`` and so on.
    """
    cfg = dict(config or {})
    cfg["configurable"] = {**cfg.get("configurable", {}), CONFIG_KEY: context}
    tracer = Tracer(workflow, task_input, runtime="langgraph")
    state: dict[str, Any] = dict(task_input)
    writer: dict[str, str] = {}
    seen: dict[str, int] = {}
    for update in graph.stream(task_input, cfg, stream_mode="updates"):
        for node, changes in update.items():
            seen[node] = seen.get(node, 0) + 1
            step_id = node if seen[node] == 1 else f"{node}_{seen[node]}"
            info = _info(node, nodes)
            keys = [k for k in (info.reads if info.reads is not None else state) if k in state]
            with tracer.step(step_id, agent=info.agent, kind=info.kind, reads=_refs(keys, writer)) as st:
                st.outputs = dict(changes or {})
            for k, v in (changes or {}).items():
                state[k] = v
                writer[k] = step_id
    return tracer.trace()


def workflow_from_graph(builder: Any, order: list[str], key: str, title: str, checks: list[CheckDef],
                        truth: Callable[[], Mapping[str, Callable[..., Any]]],
                        nodes: Mapping[str, NodeInfo] | None = None, description: str = "") -> WorkflowDef:
    """A Granite workflow whose steps are the graph's nodes, run in ``order`` (the path of the recorded run).

    Each step rebuilds the state the node would have seen (the task plus every earlier update) and calls the node's
    runnable directly, with Granite's step context in the config. Reads follow the declared keys, as in
    :func:`trace_graph`, so a trace recorded either way has the same lineage.
    """
    specs = {name: builder.nodes[name] for name in order}
    writer: dict[str, str] = {}
    steps: list[StepDef] = []
    for name in order:
        info = _info(name, nodes)
        reads = _refs(list(info.reads), writer) if info.reads is not None else []

        def run(ctx: StepContext, _name: str = name) -> dict[str, Any]:
            state: dict[str, Any] = dict(ctx.task)
            for out in ctx.outputs.values():
                state.update(out)
            # What the runner resolved for this step wins: it is what the step received, including a value damaged
            # in transit (an input-stage fault). Found by benchmark v2, run 1: without this, such faults vanished.
            for ref, value in ctx.inputs.items():
                state[ref.split(".", 1)[1]] = value
            result = specs[_name].runnable.invoke(state, {"configurable": {CONFIG_KEY: ctx}})
            return dict(result or {})

        steps.append(StepDef(name, info.agent, info.kind, f"LangGraph node {name}", reads, run))
        for out_key in _outputs_of(name, nodes):
            writer[out_key] = name
    return WorkflowDef(key=key, title=title, steps=steps, checks=[c.model_copy() for c in checks], repairs={},
                       truth=truth, description=description)


def _outputs_of(name: str, nodes: Mapping[str, NodeInfo] | None) -> list[str]:
    info = (nodes or {}).get(name)
    return list(info.writes) if info else []


def fork_replay(graph: Any, config: dict[str, Any], after_node: str, patch: dict[str, Any]) -> dict[str, Any]:
    """LangGraph checkpoint fork: overwrite ``after_node``'s output with ``patch`` and run the rest of the graph.

    ``graph`` must be compiled with a checkpointer and ``config`` must name the thread of a finished run. Returns the
    final state of the forked run. The fork becomes the newest checkpoint of the same thread; the original run stays
    in the thread's history.
    """
    history = list(graph.get_state_history(config))  # newest first
    for newer, older in zip(history, history[1:], strict=False):
        if after_node in (older.next or ()):  # ``newer`` is the checkpoint right after after_node ran
            forked = graph.update_state(newer.config, patch, as_node=after_node)
            result: dict[str, Any] = graph.invoke(None, forked)
            return result
    raise ValueError(f"no checkpoint after node '{after_node}' in this thread")


__all__ = ["CONFIG_KEY", "NodeInfo", "fork_replay", "trace_graph", "workflow_from_graph"]
