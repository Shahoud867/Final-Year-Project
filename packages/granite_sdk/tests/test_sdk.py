"""SDK tracer and LangGraph adapter (F13)."""

from __future__ import annotations

from typing import TypedDict

import pytest
from granite_core.attribution import attribute
from granite_core.checks import CheckDef, CheckStatus, evaluate_checks
from granite_core.experiment import run_experiment
from granite_core.runner import run_workflow

from granite_sdk import Tracer
from granite_sdk.langgraph import NodeInfo, fork_replay, trace_graph, workflow_from_graph


def test_tracer_fills_inputs_from_reads_and_builds_a_valid_trace():
    t = Tracer("calc", {"x": 2})
    with t.step("add", agent="Adder", reads=["task.x"]) as st:
        st.outputs = {"y": st.inputs["task.x"] + 3}
    with t.step("show", agent="Writer", reads=["add.y"]) as st:
        st.outputs = {"text": f"{st.inputs['add.y']}"}
    trace = t.trace()
    assert [s.step_id for s in trace.steps] == ["add", "show"] and trace.steps[1].inputs == {"add.y": 5}
    assert trace.run.status == "completed" and trace.run.final_output == {"text": "5"}


def test_an_exception_is_recorded_and_raised_again():
    t = Tracer("calc", {})
    with pytest.raises(RuntimeError), t.step("bad", agent="A") as st:
        st.outputs = {"never": 1}
        raise RuntimeError("tool down")
    trace = t.trace()
    assert trace.run.status == "errored" and "tool down" in trace.steps[0].error and trace.steps[0].outputs == {}


class S(TypedDict, total=False):
    x: int
    y: int
    z: int


def _graph(bump: int = 1):
    from langgraph.graph import END, START, StateGraph

    def a(state):
        return {"y": state["x"] + bump}

    def b(state):
        return {"z": state["y"] * 2}

    g = StateGraph(S)
    g.add_node("a", a)
    g.add_node("b", b)
    g.add_edge(START, "a")
    g.add_edge("a", "b")
    g.add_edge("b", END)
    return g


NODES = {"a": NodeInfo(agent="Adder", reads=("x",), writes=("y",)), "b": NodeInfo(agent="Doubler", reads=("y",),
                                                                                   writes=("z",))}
CHECKS = [CheckDef(id="OUT", name="z is twice x plus one", scope="outcome", step="b", expression="b.z == (task.x + 1) * 2"),
          CheckDef(id="ADD", name="a adds one", scope="step", step="a", expression="a.y == task.x + 1")]


def test_trace_graph_records_nodes_in_order_with_lineage():
    trace = trace_graph(_graph().compile(), {"x": 3}, "toy", NODES)
    assert [(s.step_id, s.agent) for s in trace.steps] == [("a", "Adder"), ("b", "Doubler")]
    assert trace.steps[1].reads == ["a.y"] and trace.steps[0].reads == ["task.x"] and trace.run.runtime == "langgraph"
    assert trace.run.final_output == {"z": 8}


def test_a_langgraph_fault_is_found_and_confirmed_by_replay_under_granite():
    trace = trace_graph(_graph(bump=2).compile(), {"x": 3}, "toy", NODES)  # the adder is wrong: 3 + 2
    results = evaluate_checks(trace, CHECKS)
    assert {r.check_id: r.status for r in results} == {"OUT": CheckStatus.FAIL, "ADD": CheckStatus.FAIL}
    assert attribute(trace, results, "b")[0].step_id == "a"
    defn = workflow_from_graph(_graph(bump=2), ["a", "b"], "toy", "Toy", CHECKS, dict, NODES)
    exp = run_experiment(defn, trace, "a", None, 3, 2, ["OUT"])
    assert exp.summary.verdict.value == "confirmed" and exp.intervention.patches == {"y": 4}


def test_workflow_from_graph_runs_the_nodes_like_langgraph_does():
    defn = workflow_from_graph(_graph(), ["a", "b"], "toy", "Toy", CHECKS, dict, NODES)
    out = run_workflow(defn, {"x": 3}, None)
    native = trace_graph(_graph().compile(), {"x": 3}, "toy", NODES)
    assert [s.outputs for s in out.trace.steps] == [s.outputs for s in native.steps]
    assert [s.reads for s in out.trace.steps] == [s.reads for s in native.steps]


def test_fork_replay_overwrites_a_node_output_and_runs_on():
    from langgraph.checkpoint.memory import InMemorySaver

    graph = _graph(bump=2).compile(checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": "t"}}
    graph.invoke({"x": 3}, cfg)
    assert fork_replay(graph, cfg, "a", {"y": 4})["z"] == 8
    assert any(s.values.get("z") == 10 for s in graph.get_state_history(cfg))  # the original run stays in history
    with pytest.raises(ValueError):
        fork_replay(graph, cfg, "zz", {"y": 1})


def test_a_value_damaged_in_transit_reaches_the_node_under_granite():
    # Benchmark v2, run 1: input-stage faults were lost because the node rebuilt its input from the state.
    from dataclasses import dataclass

    @dataclass
    class Drift:
        fault_type: str = "drift"
        target_step: str = "b"
        stage: str = "input"

        def apply(self, outputs, inputs):
            from granite_core.runner import FaultRecord

            return {**outputs, "a.y": outputs["a.y"] + 10}, FaultRecord(
                fault_type="drift", target_step="b", field_path="inputs.a.y", original_value=0, injected_value=0)

    defn = workflow_from_graph(_graph(), ["a", "b"], "toy", "Toy", CHECKS, dict, NODES)
    out = run_workflow(defn, {"x": 3}, None, fault=Drift())
    assert out.trace.steps[0].outputs == {"y": 4} and out.trace.steps[1].outputs == {"z": 28}
