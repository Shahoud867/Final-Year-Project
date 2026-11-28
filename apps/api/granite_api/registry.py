"""Workflows the API can run. Adding a workflow means adding one entry here (the core stays unchanged)."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import math_crew
import refund_desk_langgraph as langgraph_app
from granite_core.runner import Fault, WorkflowDef
from pydantic import BaseModel, ConfigDict, Field, field_validator
from refund_desk import FAULT_TYPES, WORKFLOW_KEY, build_workflow, default_store, make_fault

from .errors import ProblemError

EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,120}\.[^@\s]{2,24}$")
ORDER_ID = re.compile(r"^#W\d{3,12}$")


class RefundTask(BaseModel):
    """A refund request as the Refund Desk accepts it."""
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=3, max_length=2000)
    email: str = Field(max_length=190)
    order_id: str

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        if not EMAIL.match(v):
            raise ValueError("must look like name@example.com")
        return v

    @field_validator("order_id")
    @classmethod
    def _order(cls, v: str) -> str:
        if not ORDER_ID.match(v):
            raise ValueError("must look like #W1234567")
        return v


@dataclass(frozen=True)
class WorkflowEntry:
    """What the API needs to offer a workflow: builder, examples, faults and input validation."""
    key: str
    title: str
    description: str
    module: str  # the importable package, named in exported regression tests
    build: Callable[[str], WorkflowDef]
    examples: Callable[[], list[dict[str, Any]]]
    fault_types: tuple[str, ...]
    make_fault: Callable[[str | None], Fault | None]
    validate_task: Callable[[dict[str, Any]], dict[str, Any]]
    runnable: bool = True  # False for workflows that exist only as imported traces (Granite cannot execute them)
    cassette: str = "refund_desk_v1.json"  # recorded model answers, next to the configured cassette
    example_id: str = "order_id"  # the field that names an example task (Fault Lab picks tasks by it)
    task_fields: tuple[str, ...] = ("message", "email", "order_id")  # what a run of an example task takes


def _validate_refund(raw: dict[str, Any]) -> dict[str, Any]:
    return RefundTask.model_validate(raw).model_dump()


class MathTask(BaseModel):
    """A GSM8K problem as the Math Crew accepts it: one of the pinned problems, so its answer is known."""
    model_config = ConfigDict(extra="forbid")

    problem_id: str = Field(max_length=40)
    question: str = Field(default="", max_length=2000)

    @field_validator("problem_id")
    @classmethod
    def _known(cls, v: str) -> str:
        if v not in math_crew.default_store().problems:
            raise ValueError("must be a problem of the pinned GSM8K snapshot (see the examples)")
        return v


def _validate_math(raw: dict[str, Any]) -> dict[str, Any]:
    task = MathTask.model_validate(raw)
    question = math_crew.default_store().problems[task.problem_id]["question"]
    if task.question and task.question.strip() != question:
        raise ProblemError(422, "Question does not match", "Send the problem's own question, or leave it out.")
    return {"problem_id": task.problem_id, "question": question}


WORKFLOWS: dict[str, WorkflowEntry] = {
    WORKFLOW_KEY: WorkflowEntry(
        key=WORKFLOW_KEY,
        title="Refund Desk",
        description="Five-step customer-support refund workflow on synthetic tau-bench retail data.",
        module="refund_desk",
        build=lambda model: build_workflow(default_store(), model),
        examples=lambda: default_store().example_tasks(12),
        fault_types=tuple(sorted(FAULT_TYPES)),
        make_fault=make_fault,
        validate_task=_validate_refund,
    ),
    langgraph_app.WORKFLOW_KEY: WorkflowEntry(
        key=langgraph_app.WORKFLOW_KEY,
        title="Refund Desk on LangGraph",
        description="The same five agents wired as a LangGraph graph; Granite runs and replays its nodes.",
        module="refund_desk_langgraph",
        build=lambda model: langgraph_app.build_workflow(default_store(), model),
        examples=lambda: default_store().example_tasks(12),
        fault_types=tuple(sorted(FAULT_TYPES)),
        make_fault=make_fault,
        validate_task=_validate_refund,
    ),
    math_crew.WORKFLOW_KEY: WorkflowEntry(
        key=math_crew.WORKFLOW_KEY,
        title="Math Crew",
        description="Four agents solve grade-school maths word problems (GSM8K); they make their own mistakes too.",
        module="math_crew",
        build=lambda model: math_crew.build_workflow(math_crew.default_store(), model),
        examples=lambda: math_crew.default_store().example_tasks(12),
        fault_types=tuple(sorted(math_crew.FAULT_TYPES)),
        make_fault=math_crew.make_fault,
        validate_task=_validate_math,
        cassette="math_crew_v1.json",
        example_id="problem_id",
        task_fields=("problem_id",),
    ),
}


def _imported_only(key: str, title: str, description: str) -> WorkflowEntry:
    """A workflow Granite stores and analyses but cannot run: no steps, no faults, no replay."""
    def build(_model: str) -> WorkflowDef:
        return WorkflowDef(key=key, title=title, steps=[], checks=[], repairs={}, truth=dict, description=description)

    def refuse(_raw: dict[str, Any]) -> dict[str, Any]:
        raise ProblemError(422, "Import only", f"{title} traces are imported, not run. Use POST /api/imports.")

    return WorkflowEntry(key=key, title=title, description=description, module="", build=build, examples=list,
                         fault_types=(), make_fault=lambda _name: None, validate_task=refuse, runnable=False)


WORKFLOWS.update({
    "imported": _imported_only("imported", "Imported trace",
                               "A Granite Trace v1 file Granite cannot run: checked and ranked, not replayed."),
    "whowhen": _imported_only("whowhen", "Who&When log",
                              "A failure log of the Who&When benchmark (ICML 2025), converted step by step."),
})


def registry_entry(key: str) -> WorkflowEntry:
    """The registry entry of a workflow, or a 404 problem."""
    entry = WORKFLOWS.get(key)
    if entry is None:
        raise ProblemError(404, "Unknown workflow", f"No workflow named '{key}'. Available: {', '.join(WORKFLOWS)}.")
    return entry
