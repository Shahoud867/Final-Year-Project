"""Math Crew: safe calculator, source of truth, faults and the checks that catch them (scripted model, no network)."""

from __future__ import annotations

import json

import pytest
from granite_core.checks import CheckStatus, evaluate_checks
from granite_core.llm import Completion, LLMRequest
from granite_core.runner import run_workflow

from math_crew import FAULT_TYPES, build_workflow, default_store, evaluate, make_fault
from math_crew.store import ExpressionError

PROBLEM = "gsm8k-test-0000"  # Janet's ducks: (16 - 3 - 4) * 2 = 18


class Scripted:
    """Answers each step like a careful model would for the ducks problem."""

    def __init__(self, expression: str = "(16 - 3 - 4) * 2") -> None:
        self.expression = expression

    def complete(self, request: LLMRequest) -> Completion:
        system = request.messages[0]["content"]
        if "list every quantity" in system:
            text = json.dumps({"quantities": [{"name": "eggs", "value": 16}, {"name": "breakfast", "value": 3},
                                              {"name": "muffins", "value": 4}, {"name": "price", "value": 2}]})
        elif "plan the calculation" in system:
            text = json.dumps({"expression": self.expression})
        else:
            result = request.messages[1]["content"].rsplit("Result: ", 1)[1]
            text = f"Janet makes ${result} every day."
        return Completion(text=text, model=request.model, provider="scripted", tokens_in=1, tokens_out=1,
                          latency_ms=1, recorded=False)


def task() -> dict[str, str]:
    store = default_store()
    return {"problem_id": PROBLEM, "question": store.problems[PROBLEM]["question"]}


def results(fault=None, expression="(16 - 3 - 4) * 2"):
    defn = build_workflow()
    out = run_workflow(defn, task(), Scripted(expression), fault=make_fault(fault), seed=1)
    return out, {r.check_id: r.status for r in evaluate_checks(out.trace, defn.checks, defn.truth())}


def test_calculator_is_safe_arithmetic_only():
    assert evaluate("(16 - 3 - 4) * 2") == 18 and evaluate("7 / 2") == 3.5 and evaluate("-3 + 1") == -2
    for bad in ["__import__('os')", "2 ** 999999", "a + 1", "", "1/0", "open('x')"]:
        with pytest.raises(ExpressionError):
            evaluate(bad)


def test_snapshot_answers_are_the_reference_answers():
    store = default_store()
    assert len(store.problems) == 30 and store.answer(PROBLEM) == 18


def test_a_correct_run_passes_every_check():
    out, status = results()
    assert out.trace.run.status == "completed" and set(status.values()) == {CheckStatus.PASS}


def test_a_natural_planning_mistake_is_caught_at_the_planner():
    _, status = results(expression="16 - 3 - 4 * 2")  # a precedence slip a small model makes
    assert status["CHK-MATH-1"] is CheckStatus.FAIL and status["CT-PLAN"] is CheckStatus.FAIL
    assert status["CT-CALC"] is CheckStatus.PASS and status["CT-WRITER"] is CheckStatus.PASS


@pytest.mark.parametrize(("fault", "caught_by"), [("wrong_operator", "CT-PLAN"), ("calculator_drift", "CT-CALC"),
                                                  ("handoff_drift", "CT-WRITER")])
def test_each_fault_is_silent_and_caught_where_it_entered(fault, caught_by):
    out, status = results(fault)
    assert out.trace.run.status == "completed" and out.fault is not None and out.fault.fault_type == fault
    assert status["CHK-MATH-1"] is CheckStatus.FAIL and status[caught_by] is CheckStatus.FAIL


def test_unknown_fault_and_three_types():
    assert sorted(FAULT_TYPES) == ["calculator_drift", "handoff_drift", "wrong_operator"]
    with pytest.raises(ValueError):
        make_fault("nope")


def test_examples_are_ready_to_run_tasks():
    ex = default_store().example_tasks(5)
    assert len(ex) == 5 and all(e["problem_id"].startswith("gsm8k-test-") and e["question"] for e in ex)
