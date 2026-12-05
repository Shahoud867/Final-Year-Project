"""Who&When converter (F10): logs become Granite traces; the human labels stay apart from the analysis."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from granite_core.attribution import attribute
from granite_core.checks import CheckStatus, evaluate_checks

from granite_connectors.whowhen import agent_of, convert

DATA = Path(__file__).parent / "data" / "whowhen_algorithm_1.json"


@pytest.fixture
def record() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def test_every_message_becomes_a_step_in_order(record):
    case = convert(record, "Algorithm-Generated")
    assert [s.step_id for s in case.trace.steps] == [f"m{i}" for i in range(len(record["history"]))]
    assert case.trace.steps[0].reads == ["task.question"] and case.trace.steps[1].reads == ["m0.content"]
    assert case.trace.run.workflow == "whowhen" and case.trace.run.runtime == "whowhen/Algorithm-Generated"


def test_the_label_is_kept_apart_from_the_trace(record):
    case = convert(record)
    assert case.label.step_id == f"m{int(record['mistake_step'])}" and case.label.agent == record["mistake_agent"]
    dumped = case.trace.model_dump_json()
    assert record["mistake_reason"] not in dumped and "mistake" not in dumped


def test_the_outcome_check_fails_and_attribution_runs_without_the_label(record):
    case = convert(record)
    results = evaluate_checks(case.trace, case.checks, {})
    assert results[0].status is CheckStatus.FAIL and results[0].step == case.trace.steps[-1].step_id
    ranked = attribute(case.trace, results, results[0].step)
    assert ranked and all(h.method == "structural" for h in ranked)  # no step checks: ranked by position only


def test_agent_names_from_both_splits():
    assert agent_of({"role": "Orchestrator (-> WebSurfer)", "content": ""}) == "Orchestrator"
    assert agent_of({"role": "user", "name": "Computer_terminal"}) == "Computer_terminal"
    assert agent_of({"role": "WebSurfer"}) == "WebSurfer"


@pytest.mark.parametrize("bad", [{}, {"history": []}, {"history": [{"content": "x"}], "question": "q"}])
def test_refuses_a_record_that_is_not_a_who_and_when_log(bad):
    with pytest.raises(ValueError):
        convert(bad)


def test_refuses_a_mistake_step_outside_the_history(record):
    record["mistake_step"] = str(len(record["history"]) + 3)
    with pytest.raises(ValueError, match="outside"):
        convert(record)
