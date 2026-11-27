"""The workflow definition that applies to a run: the code's checks, the check editor's versions, the run's own checks.

Three layers, later ones win per check id:

1. the checks a workflow package defines in code;
2. checks written or changed in the check editor (F3), stored as versions in ``check_versions``; the newest version
   of each check id applies, and a version can switch a check off;
3. checks that belong to one run only (``run_checks``), such as the outcome check of an imported Who&When log or the
   checks sent along with an imported trace.

Every place that evaluates checks or plans a replay asks this module, so a check edited in the editor is the one the
next run, replay or investigation uses. Results already stored keep the version they were made with.
"""

from __future__ import annotations

import copy
from dataclasses import replace

from granite_core.checks import CheckDef
from granite_core.runner import WorkflowDef
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models import CheckVersion, Run, RunCheckSet
from ..registry import registry_entry


def editor_checks(session: Session, workflow_key: str) -> dict[str, CheckDef]:
    """The newest editor version of each check of a workflow (switched-off checks included, with enabled=False)."""
    latest = (session.query(CheckVersion.check_id, func.max(CheckVersion.version))
              .filter(CheckVersion.workflow_key == workflow_key).group_by(CheckVersion.check_id).subquery())
    rows = (session.query(CheckVersion)
            .join(latest, (CheckVersion.check_id == latest.c.check_id) & (CheckVersion.version == latest.c[1]))
            .filter(CheckVersion.workflow_key == workflow_key).all())
    return {r.check_id: CheckDef.model_validate(r.definition) for r in rows}


def merge(base: list[CheckDef], *layers: dict[str, CheckDef]) -> list[CheckDef]:
    """Checks in order: the base list with replacements in place, then new ids in the order they were added."""
    out = {c.id: c for c in base}
    for layer in layers:
        out.update(layer)
    return [c.model_copy() for c in out.values()]


def definition(session: Session, workflow_key: str, model: str, run: Run | None = None) -> WorkflowDef:
    """The workflow as it applies now, or to ``run`` when given (its run-only checks included)."""
    defn = registry_entry(workflow_key).build(model)
    own: dict[str, CheckDef] = {}
    if run is not None:
        row = session.get(RunCheckSet, run.id)
        if row is not None:
            own = {c["id"]: CheckDef.model_validate(c) for c in row.checks}
    checks = merge(defn.checks, editor_checks(session, workflow_key), own)
    return replace(defn, checks=checks, repairs=copy.deepcopy(defn.repairs))


def for_run(session: Session, run: Run) -> WorkflowDef:
    """Shorthand: the definition that applies to an existing run."""
    return definition(session, run.workflow_key, run.model, run)


__all__ = ["definition", "editor_checks", "for_run", "merge"]
