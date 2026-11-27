"""Check editor (F3): write a check, try it on a stored run, save it as a new version, switch it off.

Versions are append-only. The newest version of a check id applies to every run, replay and investigation that
starts after it was saved (:mod:`.definitions`); results already stored keep the version they were made with, so a
saved finding never changes under a reviewer's feet. A check is validated before it is saved: its expression must
compile in the check language (no attribute tricks, no imports, a bounded depth), it must name a step of the
workflow, and the truth functions it calls must exist.
"""

from __future__ import annotations

import ast
from typing import Any, Literal

from granite_core.checks import CheckDef, evaluate_check
from granite_core.dsl import DSLError, compile_expression
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ..errors import ProblemError
from ..models import CheckVersion, Run
from ..registry import registry_entry
from .common import audit
from .definitions import editor_checks
from .privacy import protect, stored_trace

Origin = Literal["code", "editor"]


def _code_checks(key: str) -> dict[str, CheckDef]:
    return {c.id: c for c in registry_entry(key).build("editor").checks}


def _truth_names(key: str) -> list[str]:
    return sorted(registry_entry(key).build("editor").truth())


def _validate(key: str, check: CheckDef) -> None:
    entry = registry_entry(key)
    if not entry.runnable:
        raise ProblemError(409, "Not editable", f"{entry.title} traces are imported with their own checks.")
    steps = entry.build("editor").step_ids()
    if check.step not in steps:
        raise ProblemError(422, "Unknown step", f"'{check.step}' is not a step of this workflow ({', '.join(steps)}).")
    try:
        compile_expression(check.expression)
    except DSLError as exc:
        raise ProblemError(422, "Invalid expression", str(exc)) from None
    truth = set(_truth_names(key))
    called = {n.attr for n in ast.walk(ast.parse(check.expression, mode="eval"))
              if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "truth"}
    unknown = sorted(called - truth)
    if unknown:
        raise ProblemError(422, "Unknown truth function",
                           f"truth.{unknown[0]} does not exist. Available: {', '.join(sorted(truth))}.")
    used = {n.id for n in ast.walk(ast.parse(check.expression, mode="eval")) if isinstance(n, ast.Name)}
    names = set(steps) | {"task", "truth"} | {"approx", "sum", "len", "round", "abs", "min", "max", "contains",
                                               "number_in", "pluck", "all", "any", "True", "False", "None"}
    strangers = sorted(used - names)
    if strangers:
        raise ProblemError(422, "Unknown name", f"'{strangers[0]}' is not a step, 'task', 'truth' or a function.")


def parse_check(raw: dict[str, Any]) -> CheckDef:
    """A check from the editor's form, or a 422 problem naming the field."""
    try:
        return CheckDef.model_validate(raw)
    except ValidationError as exc:
        errors = [{"field": ".".join(str(p) for p in e["loc"]), "message": str(e["msg"])} for e in exc.errors()]
        raise ProblemError(422, "Invalid check", "The check is not complete.", errors=errors) from None


def list_checks(session: Session, key: str) -> dict[str, Any]:
    """The checks that apply now, where each comes from, and what the editor can use."""
    entry = registry_entry(key)
    code, edits = _code_checks(key), editor_checks(session, key)
    out = []
    for cid in [*code, *[c for c in edits if c not in code]]:
        check = edits.get(cid) or code[cid]
        origin: Origin = "editor" if cid in edits else "code"
        out.append({"check": check.model_dump(mode="json"), "origin": origin, "in_code": cid in code})
    defn = entry.build("editor")
    return {"workflow": key, "checks": out, "steps": [{"id": s.step_id, "agent": s.agent} for s in defn.steps],
            "truth_functions": _truth_names(key)}


def versions(session: Session, key: str, check_id: str) -> list[dict[str, Any]]:
    """Every saved version of one check, newest first; version 0 stands for the one in code, if any."""
    rows = (session.query(CheckVersion).filter_by(workflow_key=key, check_id=check_id)
            .order_by(CheckVersion.version.desc()).all())
    out = [{"version": r.version, "check": r.definition, "author": r.author, "note": r.note,
            "created_at": r.created_at.isoformat()} for r in rows]
    code = _code_checks(key).get(check_id)
    if code is not None:
        out.append({"version": 0, "check": code.model_dump(mode="json"), "author": "code", "note": "as defined in code",
                    "created_at": None})
    if not out:
        raise ProblemError(404, "Check not found", f"Workflow '{key}' has no check '{check_id}'.")
    return out


def save(session: Session, key: str, raw: dict[str, Any], author: str, note: str) -> CheckVersion:
    """Validate and store a new version; the version number continues from the code's and earlier versions."""
    check = parse_check(raw)
    _validate(key, check)
    last = (session.query(CheckVersion).filter_by(workflow_key=key, check_id=check.id)
            .order_by(CheckVersion.version.desc()).first())
    code = _code_checks(key).get(check.id)
    number = max(last.version if last else 0, code.version if code else 0) + 1
    stored = check.model_copy(update={"version": number})
    row = CheckVersion(workflow_key=key, check_id=check.id, version=number, definition=stored.model_dump(mode="json"),
                       author=author[:80] or "analyst", note=note[:500])
    session.add(row)
    session.flush()
    audit(session, author or "analyst", "check_saved", "check", check.id, workflow=key, version=number,
          enabled=check.enabled)
    return row


def dry_run(session: Session, key: str, raw: dict[str, Any], run_id: str) -> dict[str, Any]:
    """Evaluate an unsaved check on a stored run (on its real values; the answer is redacted like everything shown)."""
    check = parse_check(raw)
    _validate(key, check)
    run = session.get(Run, run_id)
    if run is None or run.trace is None:
        raise ProblemError(404, "Run not found", f"There is no finished run '{run_id}'.")
    if run.workflow_key != key:
        raise ProblemError(422, "Other workflow", f"Run {run_id} is a '{run.workflow_key}' run, not '{key}'.")
    truth = registry_entry(key).build(run.model).truth()
    result = evaluate_check(check.model_copy(update={"enabled": True}), stored_trace(session, run), truth)
    out: dict[str, Any] = protect(session, run.id, result.model_dump(mode="json"))
    return out


__all__ = ["dry_run", "list_checks", "parse_check", "save", "versions"]
