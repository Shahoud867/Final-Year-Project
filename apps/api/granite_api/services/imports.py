"""Trace import from a file (F10): a Granite Trace v1 document, or a Who&When failure log converted on the way in.

An imported trace is analysed like a run Granite executed: checks run, findings open, suspects are ranked. Which
checks apply:

* a trace of a workflow Granite knows (``run.workflow`` is a registered, runnable workflow) gets that workflow's
  checks, and its suspects can be verified by patch replays, as for traces imported from Phoenix or Langfuse;
* any other trace is stored under ``imported`` and gets only the checks sent with it;
* a Who&When log gets one outcome check (the benchmark marks its answer wrong) under ``whowhen``.

Imported runs are never re-executed (ADR-013). The Who&When labels are stored as ground truth (``fault_injections``),
which detection and attribution never read; they are shown only on the run page, as for an injected fault.
"""

from __future__ import annotations

from typing import Any, Literal

from granite_connectors.whowhen import convert
from granite_core.checks import CheckDef
from granite_core.runner import FaultRecord, RunOutcome
from granite_core.trace import TraceV1
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ..errors import ProblemError
from ..models import Run, RunCheckSet, new_id
from ..registry import WORKFLOWS
from .analysis import persist_outcome
from .common import audit
from .definitions import definition
from .runs import ensure_project

Format = Literal["granite", "whowhen"]


def _errors(exc: ValidationError) -> list[dict[str, str]]:
    return [{"field": ".".join(str(p) for p in e["loc"]), "message": str(e["msg"])} for e in exc.errors()][:20]


def _parse(fmt: Format, document: dict[str, Any], source: str) -> tuple[TraceV1, list[CheckDef], FaultRecord | None]:
    if fmt == "whowhen":
        try:
            case = convert(document, source or "Who&When")
        except (ValueError, ValidationError) as exc:
            raise ProblemError(422, "Not a Who&When log", str(exc)[:500]) from None
        label = FaultRecord(fault_type="whowhen_label", target_step=case.label.step_id, field_path="",
                            original_value=case.label.agent, injected_value=None,
                            note=f"{case.label.source}: {case.label.reason}"[:2000])
        return case.trace, case.checks, label
    try:
        return TraceV1.model_validate(document), [], None
    except ValidationError as exc:
        raise ProblemError(422, "Invalid trace", "The file is not a valid Granite Trace v1 document.",
                           errors=_errors(exc)) from None


def import_document(session: Session, fmt: Format, document: dict[str, Any], checks: list[dict[str, Any]] | None = None,
                    source: str = "", actor: str = "analyst") -> Run:
    """Store and analyse one imported trace; returns the new run (its findings are on it)."""
    trace, own, label = _parse(fmt, document, source)
    try:
        own += [CheckDef.model_validate(c) for c in checks or []]
    except ValidationError as exc:
        raise ProblemError(422, "Invalid check", "A check sent with the trace is not valid.",
                           errors=_errors(exc)) from None
    if len({c.id for c in own}) != len(own):
        raise ProblemError(422, "Duplicate check id", "Each check sent with a trace needs its own id.")
    known = WORKFLOWS.get(trace.run.workflow)
    key = "whowhen" if fmt == "whowhen" else (trace.run.workflow if known and known.runnable else "imported")
    entry = WORKFLOWS[key]
    if entry.runnable:
        missing = [s for s in entry.build("imported").step_ids() if trace.step(s) is None]
        if missing:
            raise ProblemError(422, "Steps do not match the workflow",
                               f"The trace says it is '{key}' but lacks step(s) {', '.join(missing)}.")
    model = next((s.model for s in trace.steps if s.model), None) or "unknown"
    run = Run(id=new_id("run"), project_id=ensure_project(session, entry).id, workflow_key=key, status="running",
              llm_mode="imported", model=model, seed=1, fault_type=label.fault_type if label else None, task_input={})
    session.add(run)
    session.flush()
    run.task_input = trace.run.task_input
    if own:
        session.add(RunCheckSet(run_id=run.id, checks=[c.model_dump(mode="json") for c in own]))
        session.flush()
    defn = definition(session, key, model, run)
    persist_outcome(session, run, defn, RunOutcome(trace=trace, fault=label, calls=[]))
    audit(session, actor, "trace_imported", "run", run.id, format=fmt, workflow=key, steps=len(trace.steps),
          checks=len(defn.checks))
    return run


__all__ = ["Format", "import_document"]
