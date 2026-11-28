"""Fix suggestion (F15) and recovered run (F16).

* **Suggestion.** For a suspect no check can correct, a language model proposes one corrected output field. It is
  stored as an ``llm_opinion`` evidence record and returned to the analyst, who can then verify it: the experiment
  replays the run with the suggested value exactly as with any other correction, under VR-1 with controls.
* **Recovered run.** Once a correction is confirmed, applying it gives the run that should have happened: the
  replay with the correction, kept as a run of its own and linked to the finding. Its checks are evaluated again, so
  the recovered run shows, not claims, that the outcome is now right. A person still decides whether to resolve the
  finding; nothing is changed in the system under test.
"""

from __future__ import annotations

from typing import Any

from granite_core.evidence import EvidenceType
from granite_core.experiment import replayable
from granite_core.repair import suggest_fix
from granite_core.runner import RunOutcome, execute_replay
from granite_core.verification import Intervention, plan_replay
from sqlalchemy.orm import Session

from ..config import Settings
from ..errors import ProblemError
from ..llm_factory import build_provider, resolve_mode
from ..models import Experiment, Finding, Hypothesis, RecoveredRun, ReplayRow, Run, new_id
from ..registry import registry_entry
from .analysis import persist_outcome
from .common import add_evidence, audit
from .definitions import for_run
from .experiments import can_reexecute
from .privacy import stored_trace


def suggest(session: Session, settings: Settings, hypothesis_id: str, mode: str | None) -> dict[str, Any]:
    """Ask the model for a correction of the suspect step; 409 when a check already names one, 422 when unusable."""
    hyp = session.get(Hypothesis, hypothesis_id)
    if hyp is None:
        raise ProblemError(404, "Hypothesis not found", f"There is no hypothesis '{hypothesis_id}'.")
    finding = session.get(Finding, hyp.finding_id)
    assert finding is not None
    run = finding.run
    defn = for_run(session, run)
    trace = stored_trace(session, run)
    if not replayable(defn, trace, hyp.step_id):
        raise ProblemError(422, "Cannot be replayed", "Granite cannot run this workflow, so a suggestion could not "
                                                      "be tested.")
    from granite_core.checks import evaluate_checks
    from granite_core.experiment import plan_intervention

    results = evaluate_checks(trace, defn.checks, defn.truth())
    planned = plan_intervention(defn, trace, hyp.step_id, results)
    if planned is not None:
        raise ProblemError(409, "A check already says the correct value",
                           f"{', '.join(planned.derived_from) or 'A repair rule'} gives the correction; verify it.")
    resolved = resolve_mode(settings, mode)
    provider = build_provider(settings, resolved, registry_entry(run.workflow_key).cassette)
    try:
        suggestion = suggest_fix(provider, trace, hyp.step_id, results, settings.model)
    except Exception as exc:  # the model is down, or recorded mode has no saved answer for this request
        raise ProblemError(503, "No suggestion", f"The model could not be asked: {type(exc).__name__}: {exc}"[:400]) \
            from None
    if suggestion is None:
        raise ProblemError(422, "No usable suggestion", "The model's answer did not name one output field of this "
                                                        "step with a new value of the same type.")
    body = {**suggestion.model_dump(mode="json"), "mode": resolved, "hypothesis_id": hyp.id}
    add_evidence(session, run.id, finding.id, EvidenceType.LLM_OPINION, f"Suggested fix for {hyp.agent}", body,
                 reproduce=f"Ask {suggestion.model} again with granite_core.repair.suggest_fix (seed 7)")
    audit(session, "analyst", "fix_suggested", "hypothesis", hyp.id, field=suggestion.field, mode=resolved)
    return body


def suggestion_intervention(hyp: Hypothesis, raw: dict[str, Any]) -> Intervention:
    """The intervention an analyst asked to verify, built from a suggestion they received."""
    field = str(raw.get("field", ""))
    if not field or "value" not in raw:
        raise ProblemError(422, "Invalid suggestion", "A suggestion needs a field and a value.")
    return Intervention(step_id=hyp.step_id, patches={field: raw["value"]}, source="suggestion",
                        description=f"Set {field} to the suggested value: {str(raw.get('reason', ''))[:200]}")


def recover(session: Session, settings: Settings, finding_id: str) -> RecoveredRun:
    """Apply the confirmed correction and keep the corrected run; repeated calls return the same run."""
    finding = session.get(Finding, finding_id)
    if finding is None:
        raise ProblemError(404, "Finding not found", f"There is no finding '{finding_id}'.")
    existing = session.get(RecoveredRun, finding_id)
    if existing is not None:
        return existing
    confirmed = [e for h in finding.hypotheses for e in h.experiments if e.verdict == "confirmed"]
    if not confirmed:
        raise ProblemError(409, "Nothing confirmed", "Apply a fix only after a correction is confirmed by replay.")
    exp: Experiment = confirmed[-1]
    run = finding.run
    if not can_reexecute(run) and (exp.intervention or {}).get("source") == "reexecute":
        raise ProblemError(409, "Cannot re-run", "This run was imported, so Granite cannot run it again.")
    passed = (session.query(ReplayRow).filter_by(experiment_id=exp.id, kind="intervention", passed=True)
              .order_by(ReplayRow.idx).first())
    if passed is None:
        raise ProblemError(409, "No passing replay", "The confirmed experiment has no replay that passed.")
    defn = for_run(session, run)
    trace = stored_trace(session, run)
    intervention = Intervention.model_validate(exp.intervention)
    provider = build_provider(settings, exp.llm_mode, registry_entry(run.workflow_key).cassette)
    outcome: RunOutcome = execute_replay(defn, trace, plan_replay(trace, intervention), provider, passed.seed,
                                         with_intervention=True)
    new = Run(id=new_id("run"), project_id=run.project_id, workflow_key=run.workflow_key, status="running",
              llm_mode=exp.llm_mode, model=run.model, seed=passed.seed, fault_type=None, task_input={})
    session.add(new)
    session.flush()
    new.task_input = trace.run.task_input
    persist_outcome(session, new, defn, outcome)
    link = RecoveredRun(finding_id=finding.id, run_id=new.id, experiment_id=exp.id, original_run_id=run.id)
    session.add(link)
    audit(session, "analyst", "fix_applied", "finding", finding.id, recovered_run=new.id, experiment=exp.id)
    session.flush()
    return link


__all__ = ["recover", "suggest", "suggestion_intervention"]
