"""Redaction before storage (FR-SEC-01, defect D-07): what is stored is tokenised; originals sit in a separate vault.

Checks always run on the original values (the source of truth knows real e-mails), then everything written to the
database is redacted: the trace, the task input, check results, findings, hypotheses, replays and evidence. The
token -> original mapping of each run is kept in ``redaction_vault``, which no endpoint returns. Two readers restore
it: replays (recorded model answers are keyed by the exact prompt, so a redacted prompt would miss) and the regression
export (its test re-runs the workflow on the real task).

Redaction is on by default and switched off with ``GRANITE_REDACT=0``; the setting reaches the session as
``session.info["redact"]``.
"""

from __future__ import annotations

from typing import Any

from granite_core.redaction import Redactor, restore
from granite_core.trace import TraceV1
from sqlalchemy.orm import Session

from ..models import RedactionVault, Run

_KEY = "redactors"


def enabled(session: Session) -> bool:
    """Whether this session stores redacted copies."""
    return bool(session.info.get("redact", False))


def vault(session: Session, run_id: str) -> dict[str, str]:
    """Token -> original value of one run (empty when nothing was redacted)."""
    cached: Redactor | None = session.info.get(_KEY, {}).get(run_id)
    if cached is not None:
        return cached.vault
    row = session.get(RedactionVault, run_id)
    return dict(row.entries) if row is not None else {}


def _redactor(session: Session, run_id: str) -> Redactor:
    cache: dict[str, Redactor] = session.info.setdefault(_KEY, {})
    if run_id not in cache:
        cache[run_id] = Redactor(vault(session, run_id))
    return cache[run_id]


def protect(session: Session, run_id: str, value: Any) -> Any:
    """The value to store for this run: redacted (and the vault updated) when redaction is on, else unchanged."""
    if not enabled(session):
        return value
    rd = _redactor(session, run_id)
    out = rd.value(value)
    entries = rd.vault
    if entries:
        row = session.get(RedactionVault, run_id)
        if row is None:
            session.add(RedactionVault(run_id=run_id, entries=entries))
        elif row.entries != entries:
            row.entries = entries
    return out


def original(session: Session, run_id: str, value: Any) -> Any:
    """``value`` with the run's tokens replaced by the original values."""
    return restore(value, vault(session, run_id))


def stored_trace(session: Session, run: Run) -> TraceV1:
    """The run's trace with original values, for replay and re-checking. Never send this to a client."""
    assert run.trace is not None
    return TraceV1.model_validate(original(session, run.id, run.trace))


def original_task(session: Session, run: Run) -> dict[str, Any]:
    """The task input as the user gave it."""
    task: dict[str, Any] = original(session, run.id, run.task_input)
    return task
