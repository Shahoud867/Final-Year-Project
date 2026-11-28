"""Turn database rows into API response objects (derived fields live here, not in the tables)."""

from __future__ import annotations

from typing import Any, Literal

from granite_core.checks import evaluate_checks
from granite_core.evidence import EvidenceRecord, EvidenceType, verify_evidence
from granite_core.experiment import plan_intervention
from granite_core.lifecycle import Event, FindingStatus, allowed_events, verification_level
from granite_core.lineage import edges
from granite_core.trace import TASK, TraceV1, split_read
from sqlalchemy import func
from sqlalchemy.orm import Session, object_session

from .models import Batch, BatchRun, Evidence, Finding, Investigation, RecoveredRun, Run
from .schemas import (
    BatchOut,
    EvidenceOut,
    ExperimentOut,
    FaultOut,
    FindingDetail,
    FindingSummary,
    HypothesisOut,
    InvestigationOut,
    LeadOut,
    ReplayOut,
    ReviewOut,
    RunDetail,
    RunSummary,
)
from .services.definitions import for_run
from .services.experiments import can_reexecute
from .services.privacy import stored_trace
from .services.reviews import AWAITING_REVIEW

USER_ACTIONS = {
    Event.VERIFY_STARTED: "verify",
    Event.REVIEW_ACCEPT: "accept",
    Event.REVIEW_REJECT: "reject",
    Event.RESOLVE: "resolve",
    Event.WONT_FIX: "wont_fix",
}


# Evidence reads in the order an investigation unfolds: the failed check, the symptom, the candidates, the experiment.
EVIDENCE_ORDER = [t.value for t in (
    EvidenceType.CHECK_COMPUTATION, EvidenceType.STEP_SNAPSHOT, EvidenceType.PROVENANCE_PATH,
    EvidenceType.VERDICT_COMPUTATION, EvidenceType.REPLAY_OUTPUT, EvidenceType.DIFF, EvidenceType.REVIEWER_NOTE,
)]


def evidence_sort_key(e: Evidence) -> tuple[int, str, str]:
    """Order evidence by investigation stage, then by time."""
    rank = EVIDENCE_ORDER.index(e.type) if e.type in EVIDENCE_ORDER else len(EVIDENCE_ORDER)
    return rank, e.created_at.isoformat(), e.title


def lead_of(f: Finding) -> LeadOut | None:
    """The confirmed suspect, else the first-ranked one, with the counts of its latest finished experiment."""
    if not f.hypotheses:
        return None
    h = next((h for h in f.hypotheses if h.status == "confirmed"), f.hypotheses[0])
    done = [e.summary for e in h.experiments if e.summary]
    s = done[-1] if done else {}
    return LeadOut(
        step_id=h.step_id, agent=h.agent, status=h.status,
        fix_pass=s.get("k_pass"), fix_n=s.get("n_completed"),
        control_pass=s.get("c_pass"), control_n=s.get("m_completed"),
    )


def finding_summary(f: Finding) -> FindingSummary:
    """A finding with its verification level and the suspect it leads with."""
    out = FindingSummary.model_validate(f)
    out.verification_level = verification_level(FindingStatus(f.status))
    out.lead = lead_of(f)
    return out


def run_summary(session: Session, run: Run) -> RunSummary:
    """A run with its finding and failed-check counts."""
    out = RunSummary.model_validate(run)
    out.finding_count = len(run.findings)
    out.failed_checks = sum(1 for c in run.check_results if c.status == "fail")
    return out


def run_detail(run: Run) -> RunDetail:
    """A run with trace, check results, findings and injected fault."""
    base = RunSummary.model_validate(run).model_dump()
    detail = RunDetail.model_validate(
        {
            **base,
            "trace": run.trace,
            "trace_sha256": run.trace_sha256,
            "check_results": run.check_results,
            "findings": [finding_summary(f) for f in run.findings],
            "injected_fault": FaultOut.model_validate(run.fault) if run.fault else None,
        },
        from_attributes=True,
    )
    detail.finding_count = len(run.findings)
    detail.failed_checks = sum(1 for c in run.check_results if c.status == "fail")
    return detail


def evidence_out(e: Evidence) -> EvidenceOut:
    """An evidence record with its hash re-checked."""
    out = EvidenceOut.model_validate(e)
    out.hash_valid = verify_evidence(
        EvidenceRecord(type=EvidenceType(e.type), payload=e.payload, sha256=e.sha256, reproduce=e.reproduce)
    )
    return out


def experiment_out(e: Any) -> ExperimentOut:
    """An experiment with its replays."""
    out = ExperimentOut.model_validate(e)
    out.replays = [ReplayOut.model_validate(r) for r in e.replays]
    return out


def finding_detail(session: Session, f: Finding) -> FindingDetail:
    """A finding with hypotheses, experiments, reviews, evidence and allowed actions."""
    status = FindingStatus(f.status)
    actions = [USER_ACTIONS[ev] for ev in allowed_events(status) if ev in USER_ACTIONS]
    if f.status in AWAITING_REVIEW:
        actions.append("request_info")
    hypotheses = []
    methods = verify_methods(f.run, [h.step_id for h in f.hypotheses])
    for h in f.hypotheses:
        ho = HypothesisOut.model_validate(h)
        ho.can_verify = h.step_id in methods
        ho.verify_method = methods.get(h.step_id)
        hypotheses.append(ho)
    ev_rows = sorted(session.query(Evidence).filter(Evidence.finding_id == f.id), key=evidence_sort_key)
    experiments = [experiment_out(e) for h in f.hypotheses for e in h.experiments]
    recovered = session.get(RecoveredRun, f.id)
    return FindingDetail.model_validate(
        {
            **finding_summary(f).model_dump(),
            "detail": f.detail,
            "hypotheses": hypotheses,
            "experiments": experiments,
            "reviews": [ReviewOut.model_validate(r) for r in f.reviews],
            "evidence": [evidence_out(e) for e in ev_rows],
            "allowed_actions": actions,
            "investigations": [investigation_out(i) for i in
                               session.query(Investigation).filter(Investigation.finding_id == f.id)
                               .order_by(Investigation.created_at)],
            "can_export_regression": any(e.verdict == "confirmed" for h in f.hypotheses for e in h.experiments),
            "can_recover": any(e.verdict == "confirmed" for h in f.hypotheses for e in h.experiments),
            "recovered_run_id": recovered.run_id if recovered else None,
        }
    )


def verify_methods(run: Run, step_ids: list[str]) -> dict[str, Literal["patch", "reexecute"]]:
    """How a replay could test each step: ``patch`` when a failed check (or a repair rule) says what its output should
    be, ``reexecute`` when Granite can run the step again instead (runs it executed itself, ADR-013). Steps nothing
    can test are left out."""
    if run.trace is None:
        return {}
    session = object_session(run)
    assert session is not None
    defn = for_run(session, run)
    trace = stored_trace(session, run)  # checks run on the real values, as they did when the run was analysed
    results = evaluate_checks(trace, defn.checks, defn.truth())
    out: dict[str, Literal["patch", "reexecute"]] = {}
    for s in step_ids:
        planned = plan_intervention(defn, trace, s, results, allow_reexecute=can_reexecute(run))
        if planned is not None:
            out[s] = "reexecute" if planned.reexecute else "patch"
    return out


def investigation_out(i: Investigation) -> InvestigationOut:
    """An investigation with its attempts in order."""
    return InvestigationOut.model_validate(i)


def batch_out(session: Session, b: Batch) -> BatchOut:
    """A Fault Lab batch with per-condition counts, computed from its runs.

    Ground truth (which fault was injected) is used here only to score the batch, as on the run page.
    """
    runs = (session.query(Run).join(BatchRun, BatchRun.run_id == Run.id)
            .filter(BatchRun.batch_id == b.id).order_by(BatchRun.position).all())
    groups: dict[str, dict[str, int]] = {}
    for r in runs:
        g = groups.setdefault(r.fault_type or "none", {"runs": 0, "finished": 0, "completed": 0, "errored": 0,
                                                       "with_finding": 0})
        g["runs"] += 1
        if r.status in ("completed", "errored"):
            g["finished"] += 1
            g[r.status] += 1
        if r.status == "completed" and r.findings:
            g["with_finding"] += 1
    out = BatchOut.model_validate(b)
    out.groups = groups
    out.runs = [run_summary(session, r) for r in runs]
    return out


def graph(run: Run) -> dict[str, Any]:
    """Nodes and data-flow edges of one run, with each node's check status for colouring."""
    if run.trace is None:
        return {"nodes": [], "edges": []}
    trace = TraceV1.model_validate(run.trace)
    failed_steps = {c.step for c in run.check_results if c.status == "fail"}
    symptoms = {f.symptom_step for f in run.findings}
    nodes: list[dict[str, Any]] = [{"id": TASK, "label": "Task input", "kind": "input", "status": "ok"}]
    for s in trace.steps:
        status = "error" if s.error else "failed" if s.step_id in failed_steps else "ok"
        nodes.append(
            {"id": s.step_id, "label": s.agent, "kind": s.kind, "status": status, "symptom": s.step_id in symptoms}
        )
    out_edges = [{"source": e.src, "target": e.dst, "field": e.field} for e in edges(trace)]
    for s in trace.steps:
        fields = [split_read(r)[1] for r in s.reads if split_read(r)[0] == TASK]
        if fields:
            out_edges.append({"source": TASK, "target": s.step_id, "field": ", ".join(fields)})
    return {"nodes": nodes, "edges": out_edges}


def count_by_status(session: Session) -> dict[str, int]:
    """Number of findings per status."""
    rows = session.query(Finding.status, func.count()).group_by(Finding.status).all()
    return {status: n for status, n in rows}
