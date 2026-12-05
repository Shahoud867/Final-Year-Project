"""Verification experiment orchestration on a toy workflow (TC-VER-01..05)."""

from __future__ import annotations

from dataclasses import replace

import pytest

from granite_core.checks import CheckDef
from granite_core.experiment import run_experiment
from granite_core.runner import run_workflow
from granite_core.verification import RepairRule, ReplayUnavailable, Verdict
from tests.test_runner import AddOne, Scripted, make_defn

OUTCOME = CheckDef(id="CHK-1", name="message carries 2n", type="assert", scope="outcome", step="s3",
                   expression="approx(number_in(s3.message), task.n * 2)")


def toy():
    return replace(make_defn(), checks=[OUTCOME], repairs={"s1": [RepairRule(field="n", expression="task.n * 2")]})


def poisoned():
    return run_workflow(toy(), {"n": 5}, Scripted(), fault=AddOne()).trace


def test_fixing_the_poisoned_step_is_confirmed_and_controls_stay_broken() -> None:
    exp = run_experiment(toy(), poisoned(), "s1", Scripted(), n=4, m=2, target_check_ids=["CHK-1"])
    assert exp.summary.verdict is Verdict.CONFIRMED and (exp.summary.k_pass, exp.summary.c_pass) == (4, 0)
    assert [r.kind for r in exp.replays] == ["intervention"] * 4 + ["control"] * 2
    assert len({r.seed for r in exp.replays}) == 6  # every replay and control gets its own seed


def test_fixing_an_innocent_step_is_refuted() -> None:
    defn = replace(toy(), repairs={"s2": [RepairRule(field="n", expression="s1.n")]})
    exp = run_experiment(defn, poisoned(), "s2", Scripted(), n=3, m=1, target_check_ids=["CHK-1"])
    assert exp.summary.verdict is Verdict.REFUTED


def test_endpoint_failure_midway_yields_error_not_a_verdict() -> None:
    exp = run_experiment(toy(), poisoned(), "s1", Scripted(fail_on=3), n=3, m=1, target_check_ids=["CHK-1"])
    assert exp.summary.verdict is Verdict.ERROR
    assert any(not r.completed and r.judgement is None for r in exp.replays)


def test_no_repair_rule_means_replay_unavailable() -> None:
    with pytest.raises(ReplayUnavailable, match="no repair rule"):
        run_experiment(replace(toy(), repairs={}), poisoned(), "s1", Scripted(), n=1, m=0, target_check_ids=["CHK-1"])


def test_callback_receives_each_replay_in_order_and_original_is_untouched() -> None:
    trace, seen = poisoned(), []
    before = trace.model_dump_json()
    run_experiment(toy(), trace, "s1", Scripted(), n=2, m=1, target_check_ids=["CHK-1"], on_replay=seen.append)
    assert [(r.kind, r.index) for r in seen] == [("intervention", 0), ("intervention", 1), ("control", 0)]
    assert trace.model_dump_json() == before


def test_an_explicit_intervention_overrides_the_repair_rules() -> None:
    from granite_core.verification import Intervention

    custom = Intervention(step_id="s1", patches={"n": 10}, source="user", description="analyst override")
    exp = run_experiment(replace(toy(), repairs={}), poisoned(), "s1", Scripted(), n=2, m=0,
                         target_check_ids=["CHK-1"], intervention=custom)
    assert exp.intervention.source == "user" and exp.summary.verdict is Verdict.CONFIRMED


# ---- re-execution test (ADR-013, rule VR-1/RX) ------------------------------------------------------------------


def no_rules():
    return replace(toy(), repairs={})


def test_reexecuting_the_poisoned_step_confirms_it_without_any_patch() -> None:
    exp = run_experiment(no_rules(), poisoned(), "s1", Scripted(), n=4, m=2, target_check_ids=["CHK-1"],
                         allow_reexecute=True)
    assert exp.intervention.source == "reexecute" and exp.intervention.patches == {}
    assert exp.summary.verdict is Verdict.CONFIRMED and (exp.summary.k_pass, exp.summary.c_pass) == (4, 0)
    assert exp.summary.rule_version == "VR-1/RX" and "recorded output, not luck" in exp.summary.explanation
    rerun = next(r for r in exp.replays if r.kind == "intervention")
    control = next(r for r in exp.replays if r.kind == "control")
    assert rerun.trace.steps[0].outputs == {"n": 10} and control.trace.steps[0].outputs == {"n": 11}


def test_reexecuting_an_innocent_later_step_is_inconclusive_never_refuted() -> None:
    exp = run_experiment(no_rules(), poisoned(), "s2", Scripted(), n=3, m=1, target_check_ids=["CHK-1"],
                         allow_reexecute=True)
    assert exp.summary.k_pass == 0 and exp.summary.verdict is Verdict.INCONCLUSIVE
    assert "cannot tell these apart" in exp.summary.explanation


def test_reexecution_is_inconclusive_when_the_controls_are_fixed_too() -> None:
    # a clean run whose outcome check fails for a reason the replays do not repeat: both arms pass
    flaky = run_workflow(no_rules(), {"n": 5}, Scripted(lambda r: "garbled" if r.seed is None else "ok")).trace
    defn = replace(no_rules(), checks=[OUTCOME.model_copy(update={"expression": "s3.message == 'ok:10'"})])
    exp = run_experiment(defn, flaky, "s2", Scripted(), n=2, m=2, target_check_ids=["CHK-1"], allow_reexecute=True)
    assert (exp.summary.k_pass, exp.summary.c_pass) == (2, 2) and exp.summary.verdict is Verdict.INCONCLUSIVE
    assert "a step run after it" in exp.summary.explanation


def test_plan_prefers_a_patch_and_falls_back_to_reexecution_only_when_asked() -> None:
    from granite_core.experiment import plan_intervention

    trace = poisoned()
    assert plan_intervention(toy(), trace, "s1", allow_reexecute=True).source == "truth"  # a repair rule exists
    assert plan_intervention(no_rules(), trace, "s1") is None  # off by default (an imported trace stays untestable)
    assert plan_intervention(no_rules(), trace, "s1", allow_reexecute=True).source == "reexecute"
    assert plan_intervention(no_rules(), trace, "s9", allow_reexecute=True) is None  # not a step of this workflow


def test_an_intervention_is_either_a_patch_or_a_reexecution() -> None:
    from granite_core.verification import Intervention

    with pytest.raises(ValueError, match="patches nothing"):
        Intervention(step_id="s1", patches={"n": 1}, source="reexecute")
    with pytest.raises(ValueError, match="at least one field"):
        Intervention(step_id="s1", source="check")
    assert Intervention(step_id="s1", source="reexecute").reexecute is True


def test_no_replay_is_planned_for_a_workflow_granite_cannot_run():
    from granite_core.checks import CheckDef
    from granite_core.experiment import plan_intervention, replayable
    from granite_core.runner import WorkflowDef
    from granite_core.trace import TraceV1

    trace = TraceV1.model_validate({"run": {"workflow": "other", "task_input": {"x": 2}}, "steps": [
        {"step_id": "a", "agent": "Adder", "kind": "llm", "outputs": {"y": 5}, "reads": ["task.x"]},
        {"step_id": "b", "agent": "Writer", "kind": "llm", "outputs": {"t": "5"}, "reads": ["a.y"]}]})
    check = CheckDef(id="ADD", name="adds two", scope="step", step="a", expression="a.y == task.x + 2")
    defn = WorkflowDef(key="other", title="Other", steps=[], checks=[check], repairs={}, truth=dict)
    assert not replayable(defn, trace, "a")
    assert plan_intervention(defn, trace, "a", allow_reexecute=True) is None


# ---- fix suggestion (F15) -------------------------------------------------------------------------------


class _Says:
    def __init__(self, text: str) -> None:
        self.text = text

    def complete(self, request):  # noqa: ANN001, ANN201
        from granite_core.llm import Completion

        return Completion(text=self.text, model="test", provider="t", tokens_in=1, tokens_out=1, latency_ms=1,
                          recorded=False)


def _trace():
    from granite_core.trace import TraceV1

    return TraceV1.model_validate({"run": {"workflow": "w", "task_input": {}}, "steps": [
        {"step_id": "a", "agent": "A", "kind": "llm", "outputs": {"total": 5.0, "note": "x"}}]})


def test_a_well_formed_suggestion_becomes_a_suggestion_intervention():
    from granite_core.repair import as_intervention, suggest_fix

    s = suggest_fix(_Says('{"field": "total", "value": 7, "reason": "add the missing item"}'), _trace(), "a", [], "m")
    assert s is not None and s.field == "total" and s.value == 7
    inter = as_intervention(s)
    assert inter.source == "suggestion" and inter.patches == {"total": 7} and not inter.reexecute


def test_unusable_suggestions_are_refused():
    from granite_core.repair import suggest_fix

    for text in ["not json", '{"field": "nope", "value": 1}', '{"field": "total", "value": "seven"}',
                 '{"field": "total", "value": 5.0}', '{"field": "note"}']:
        assert suggest_fix(_Says(text), _trace(), "a", [], "m") is None, text
    assert suggest_fix(_Says('{"field": "total", "value": 7}'), _trace(), "zz", [], "m") is None
