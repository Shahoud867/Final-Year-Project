"""Verification experiments: replay from a hypothesised step with and without the fix, decide with VR-1."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from granite_core.evidence import EvidenceType
from granite_core.experiment import ReplayRecord, plan_intervention, replayable, run_experiment
from granite_core.lifecycle import Event
from granite_core.verification import RULE_VERSION, RULE_VERSION_RX, Intervention, ReplayUnavailable, Verdict
from sqlalchemy.orm import Session, sessionmaker

from ..config import Settings
from ..db import session_scope
from ..errors import ProblemError
from ..jobs import JobHandle
from ..llm_factory import build_provider, resolve_mode
from ..models import Experiment, Finding, Hypothesis, ReplayRow, Run, new_id, now
from ..registry import registry_entry
from .common import add_evidence, audit, move
from .definitions import for_run
from .privacy import protect, stored_trace

BASE_SEED = 1000
VERDICT_EVENT = {
    Verdict.CONFIRMED: Event.VERDICT_CONFIRMED,
    Verdict.REFUTED: Event.VERDICT_REFUTED,
    Verdict.INCONCLUSIVE: Event.VERDICT_INCONCLUSIVE,
    Verdict.ERROR: Event.VERIFY_ERROR,
}


def can_reexecute(run: Run) -> bool:
    """Granite may run a step of this run again only if Granite executed the run itself (ADR-013).

    An imported trace was produced by someone else's system: re-running Granite's copy of the workflow would test a
    different program, so imported runs are verified by patches only.
    """
    return run.llm_mode != "imported"


def create_experiment(
    session: Session, settings: Settings, hypothesis_id: str, n: int, m: int, mode: str | None, actor: str,
    suggestion: dict[str, Any] | None = None,
) -> Experiment:
    """Validate and queue a verification; refuses a step nothing can test or an illegal state."""
    hyp = session.get(Hypothesis, hypothesis_id)
    if hyp is None:
        raise ProblemError(404, "Hypothesis not found", f"There is no hypothesis '{hypothesis_id}'.")
    finding = session.get(Finding, hyp.finding_id)
    run = session.get(Run, finding.run_id) if finding else None
    assert finding is not None and run is not None and run.trace is not None
    defn = for_run(session, run)
    trace = stored_trace(session, run)
    planned = plan_intervention(defn, trace, hyp.step_id, allow_reexecute=can_reexecute(run))
    if suggestion is not None:
        from .recovery import suggestion_intervention

        step = trace.step(hyp.step_id)
        if step is None or not replayable(defn, trace, hyp.step_id):
            raise ProblemError(422, "Cannot be replayed", "Granite cannot run this workflow; nothing can be replayed.")
        planned = suggestion_intervention(hyp, suggestion)
        if any(f not in step.outputs for f in planned.patches):
            raise ProblemError(422, "Unknown field", f"Step '{hyp.step_id}' has no output field with that name.")
    if planned is None:
        why = ("this run was imported, so Granite cannot run the step again" if not can_reexecute(run)
               else "Granite cannot run this step again")
        raise ProblemError(
            422, "Cannot be verified automatically",
            f"No failed check of step '{hyp.step_id}' says what its output should have been, and {why}. A replay "
            "would have nothing to test. Review the evidence instead.",
        )
    move(session, finding, Event.VERIFY_STARTED, actor)  # raises IllegalTransition (409) if not allowed now
    exp = Experiment(
        id=new_id("exp"), hypothesis_id=hyp.id, finding_id=finding.id, status="queued",
        llm_mode=resolve_mode(settings, mode), n=n, m=m, base_seed=BASE_SEED,
        rule_version=RULE_VERSION_RX if planned.reexecute else RULE_VERSION,
        intervention=planned.model_dump(mode="json") if planned.source == "suggestion" else None,
    )
    session.add(exp)
    session.flush()
    audit(session, actor, "experiment_created", "experiment", exp.id, hypothesis=hyp.id, n=n, m=m, mode=exp.llm_mode)
    return exp


def _store_replay(factory: sessionmaker[Session], exp_id: str, run_id: str, rec: ReplayRecord) -> None:
    with session_scope(factory) as s:
        results, final_output = protect(s, run_id, [[r.model_dump(mode="json") for r in rec.results],
                                                    rec.trace.run.final_output])
        s.add(ReplayRow(
            experiment_id=exp_id, kind=rec.kind, idx=rec.index, seed=rec.seed, completed=rec.completed,
            passed=None if rec.judgement is None else rec.judgement.passed,
            judgement=None if rec.judgement is None else rec.judgement.model_dump(mode="json"),
            results=results,
            final_output=final_output,
        ))


def experiment_job(factory: sessionmaker[Session], settings: Settings, exp_id: str) -> Callable[[JobHandle], None]:
    """Return the job that runs the experiment and stores each replay as it finishes."""
    def job(handle: JobHandle) -> None:
        with session_scope(factory) as s:
            exp = s.get(Experiment, exp_id)
            assert exp is not None
            exp.status = "running"
            hyp = s.get(Hypothesis, exp.hypothesis_id)
            assert hyp is not None
            finding = s.get(Finding, exp.finding_id)
            assert finding is not None
            run = s.get(Run, finding.run_id)
            assert run is not None and run.trace is not None
            trace = stored_trace(s, run)
            run_id, run_workflow_key = run.id, run.workflow_key
            step_id, n, m, mode = hyp.step_id, exp.n, exp.m, exp.llm_mode
            targets = [c.check_id for c in run.check_results if c.scope == "outcome" and c.status == "fail"]
            rerun_ok = can_reexecute(run)
            defn = for_run(s, run)
            chosen = Intervention.model_validate(exp.intervention) if exp.intervention else None
        done = 0

        def on_replay(rec: ReplayRecord) -> None:
            nonlocal done
            done += 1
            _store_replay(factory, exp_id, run_id, rec)
            handle.progress(done, n + m, f"{rec.kind} {rec.index + 1} finished")

        provider = build_provider(settings, mode, registry_entry(run_workflow_key).cassette)
        handle.progress(0, n + m, "starting replays")
        try:
            result = run_experiment(
                defn, trace, step_id, provider, n, m, targets, BASE_SEED, on_replay,
                allow_reexecute=rerun_ok, intervention=chosen,
            )
        except ReplayUnavailable as exc:
            _fail(factory, exp_id, str(exc))
            return
        _finish(factory, exp_id, result, trace)

    return job


def _fail(factory: sessionmaker[Session], exp_id: str, message: str) -> None:
    with session_scope(factory) as s:
        exp = s.get(Experiment, exp_id)
        assert exp is not None
        exp.status, exp.error, exp.finished_at = "error", message, now()
        finding = s.get(Finding, exp.finding_id)
        assert finding is not None
        move(s, finding, Event.VERIFY_ERROR)


def _why_unfinished(result) -> str:  # type: ignore[no-untyped-def]
    """Explain replays that could not run because recorded mode holds no saved answer for them."""
    missed = [r for r in result.replays
              if not r.completed and any("never recorded" in (step.error or "") for step in r.trace.steps)]
    if not missed:
        return ""
    return (f" {len(missed)} replay(s) needed model answers that are not in the recording, so they could not run. "
            "Recorded mode only replays saved answers; verify this step with a live model.")


def _finish(factory, exp_id, result, trace) -> None:  # type: ignore[no-untyped-def]
    summary = result.summary
    summary = summary.model_copy(update={"explanation": summary.explanation + _why_unfinished(result)})
    with session_scope(factory) as s:
        exp = s.get(Experiment, exp_id)
        assert exp is not None
        hyp = s.get(Hypothesis, exp.hypothesis_id)
        finding = s.get(Finding, exp.finding_id)
        assert hyp is not None and finding is not None
        exp.status, exp.finished_at = "done", now()
        exp.verdict, exp.summary = summary.verdict.value, summary.model_dump(mode="json")
        exp.intervention = result.intervention.model_dump(mode="json")
        hyp.status = summary.verdict.value
        move(s, finding, VERDICT_EVENT[summary.verdict])
        exp.rule_version = summary.rule_version
        seeds = {f"{r.kind}-{r.index + 1}": r.seed for r in result.replays}
        add_evidence(
            s, finding.run_id, finding.id, EvidenceType.VERDICT_COMPUTATION,
            f"Verdict for {hyp.agent}: {summary.verdict.value}",
            {"rule": summary.rule_version, "summary": exp.summary, "intervention": exp.intervention, "seeds": seeds},
            reproduce=f"Re-run experiment {exp.id} with the same seeds; replays are deterministic given the recording",
        )
        add_evidence(
            s, finding.run_id, finding.id, EvidenceType.REPLAY_OUTPUT, f"Replay outputs for {hyp.agent}",
            {"replays": [
                {"kind": r.kind, "index": r.index, "seed": r.seed, "completed": r.completed,
                 "passed": None if r.judgement is None else r.judgement.passed,
                 "final_output": r.trace.run.final_output}
                for r in result.replays
            ]},
        )
        fixed = next((r for r in result.replays if r.kind == "intervention" and r.completed), None)
        if fixed is not None:
            add_evidence(
                s, finding.run_id, finding.id, EvidenceType.DIFF, f"Original vs fixed output ({hyp.agent})",
                {"original": trace.run.final_output, "with_fix": fixed.trace.run.final_output,
                 "patched": result.intervention.patches, "method": result.intervention.source},
            )
        audit(s, "system", "experiment_finished", "experiment", exp.id, verdict=summary.verdict.value)
