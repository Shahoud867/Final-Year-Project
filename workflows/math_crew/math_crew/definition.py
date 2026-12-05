"""Math Crew workflow definition: steps with their reads, and the checks against the GSM8K reference answer."""

from __future__ import annotations

from granite_core.checks import CheckDef
from granite_core.runner import StepDef, WorkflowDef

from . import steps
from .store import ProblemStore, default_store

DEFAULT_MODEL = "llama3.2:3b"
WORKFLOW_KEY = "math_crew"

CHECKS: list[CheckDef] = [
    CheckDef(
        id="CHK-MATH-1", name="The stated answer equals the reference answer", type="truth", scope="outcome",
        step="s4", severity="high", expression="approx(number_in(s4.answer), truth.answer(task.problem_id))",
        description="The number in the final sentence must equal GSM8K's reference answer for the problem.",
    ),
    CheckDef(
        id="CT-PLAN", name="The plan computes the reference answer", type="truth", scope="step", step="s2",
        severity="high", expression="approx(truth.value_of(s2.expression), truth.answer(task.problem_id))",
        description="Evaluating the Planner's expression gives the reference answer.",
    ),
    CheckDef(
        id="CT-CALC", name="The calculator's value is what the plan evaluates to", type="truth", scope="step",
        step="s3", severity="high", expression="approx(s3.value, truth.value_of(s2.expression))",
    ),
    CheckDef(
        id="CT-WRITER", name="The answer states the computed value", type="assert", scope="step", step="s4",
        severity="high", expression="approx(number_in(s4.answer), s3.value)",
    ),
]


def build_workflow(store: ProblemStore | None = None, model: str = DEFAULT_MODEL) -> WorkflowDef:
    """Assemble the Math Crew: four steps, four checks, no repair rules (corrections come from the checks)."""
    store = store or default_store()
    step_defs = [
        StepDef("s1", "Reader", "llm", "list the quantities", ["task.question"], steps.reader(model)),
        StepDef("s2", "Planner", "llm", "plan the calculation", ["task.question", "s1.quantities"],
                steps.planner(model)),
        StepDef("s3", "Calculator", "tool", "evaluate the expression", ["s2.expression"], steps.calculator()),
        StepDef("s4", "Writer", "llm", "state the answer", ["task.question", "s3.value"], steps.writer(model)),
    ]
    return WorkflowDef(
        key=WORKFLOW_KEY, title="Math Crew", steps=step_defs, checks=[c.model_copy() for c in CHECKS], repairs={},
        truth=store.truth_functions, description="Grade-school maths word problems from GSM8K.",
        data_snapshot=store.version,
    )
