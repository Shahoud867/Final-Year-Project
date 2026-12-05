"""Refund Desk on LangGraph: same answers as the native workflow, and Granite verifies its faults by replay."""

from __future__ import annotations

from pathlib import Path

import pytest
from granite_core.checks import evaluate_checks
from granite_core.experiment import run_experiment
from granite_core.llm import Cassette, RecordedProvider
from granite_core.runner import run_workflow

refund_desk = pytest.importorskip("refund_desk")
from refund_desk import build_workflow, default_store, make_fault  # noqa: E402

from refund_desk_langgraph import build_workflow as build_graph_workflow  # noqa: E402
from refund_desk_langgraph import run_with_langgraph  # noqa: E402

CASSETTE = Path(__file__).resolve().parents[3] / "data" / "cassettes" / "refund_desk_v1.json"


@pytest.fixture
def task():
    t = next(t for t in default_store().example_tasks(12) if "(delivered)" in t["label"])
    return {k: t[k] for k in ("message", "email", "order_id")}


def provider():
    return RecordedProvider(Cassette(CASSETTE))


def test_langgraph_run_gives_the_same_steps_as_the_native_runner(task):
    native = run_workflow(build_workflow(), task, provider(), seed=1)
    graph = run_with_langgraph(task, provider(), seed=1)
    assert graph.run.runtime == "langgraph" and graph.run.status == "completed"
    assert [s.step_id for s in graph.steps] == ["s1", "s2", "s3", "s4", "s5"]
    assert graph.steps[-1].outputs == native.trace.steps[-1].outputs
    assert [s.reads for s in graph.steps] == [s.reads for s in native.trace.steps]


def test_a_stale_price_in_the_langgraph_workflow_is_confirmed_at_order_lookup(task):
    defn = build_graph_workflow()
    out = run_workflow(defn, task, provider(), fault=make_fault("stale_price"), seed=1)
    results = evaluate_checks(out.trace, defn.checks, defn.truth())
    assert any(r.check_id == "CHK-OUT-1" and r.status.value == "fail" for r in results)
    exp = run_experiment(defn, out.trace, "s2", provider(), 5, 2, ["CHK-OUT-1"])
    assert exp.summary.verdict.value == "confirmed" and exp.intervention.derived_from == ["CT-LOOKUP"]


def test_every_refund_desk_fault_is_detected_on_langgraph_too(task):
    defn = build_graph_workflow()
    for fault in ("stale_price", "dropped_item", "handoff_drift"):
        out = run_workflow(defn, task, provider(), fault=make_fault(fault), seed=1)
        results = evaluate_checks(out.trace, defn.checks, defn.truth())
        assert any(r.scope == "outcome" and r.status.value == "fail" for r in results), fault
