"""Benchmark v1 on Refund Desk: the re-execution test (ADR-013), verification as a trust label, a 7B judge.

Protocol: research/eval/prereg-v3.md (read it first; its SHA-256 is stored with the results). Same tasks, faults, seeds,
coverage levels and subsets as benchmark v0, whose 40 runs are served from the shared cassette byte for byte.

    python research/eval/benchmark_v1.py                    # live: needs `ollama serve` with llama3.2:3b and qwen2.5:7b
    python research/eval/benchmark_v1.py --offline          # replays the saved answers only (reproduces a finished run)
    python research/eval/benchmark_v1.py --cassette <copy>  # record into a working copy (merge it back afterwards)

Resumable: finished tasks are kept in the results file. Phase A (re-execution tests) runs before phase B (the 7B
judge), so the main result exists even if the judge is stopped. Writes results/<date>_benchmark-v1.{json,md}.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import re
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import benchmark_v0 as v0  # noqa: E402  (same folder; shared helpers keep v0 and v1 identical where they overlap)
from granite_api.providers import OllamaProvider  # noqa: E402
from granite_core.attribution import attribute  # noqa: E402
from granite_core.checks import CheckResult, CheckStatus, derive_findings, evaluate_checks  # noqa: E402
from granite_core.experiment import run_experiment  # noqa: E402
from granite_core.investigation import VerifyOutcome, investigate  # noqa: E402
from granite_core.llm import Cassette, LLMProvider, LLMRequest, RecordedProvider, RecordingProvider  # noqa: E402
from granite_core.runner import WorkflowDef, run_workflow  # noqa: E402
from granite_core.trace import TraceV1, split_read  # noqa: E402
from granite_core.verification import ReplayUnavailable, Verdict, reexecution_test  # noqa: E402
from refund_desk import DEFAULT_MODEL, build_workflow, default_store, make_fault  # noqa: E402

ROOT = HERE.parents[1]
DATE = "2026-12-01"
JUDGE_MODEL = "qwen2.5:7b"
N, M, BUDGET, BASE_SEED = v0.N, v0.M, v0.BUDGET, v0.BASE_SEED
LEVELS, FAULTS = v0.LEVELS, v0.FAULTS
METHODS = ["last_agent", "earliest_check", "granite_rank", "granite_verified", "granite_verified_rx"]
SOURCES = [*v0.SOURCES, "research/eval"]
JUDGE_CHECKS_PROMPT = v0.JUDGE_PROMPT + (
    " Some automatic checks also ran; their results are listed after the steps. A check can fail on a step that only "
    "passed on a wrong value it received."
)


# ---- verification with and without the re-execution fallback -----------------------------------------------------


def experiment_row(step_id: str, exp: Any, kind: str = "investigation") -> dict[str, Any]:
    row = v0.experiment_row(step_id, exp, kind)
    row["method"] = exp.intervention.source  # "check" (patch) or "reexecute"
    row["rule"] = exp.summary.rule_version
    return row


def make_verify(
    defn: WorkflowDef, trace: TraceV1, llm: LLMProvider, targets: list[str], log: list[dict[str, Any]], rx: bool
) -> Callable[[str], VerifyOutcome]:
    def verify(step_id: str) -> VerifyOutcome:
        try:
            exp = run_experiment(defn, trace, step_id, llm, N, M, targets, BASE_SEED, allow_reexecute=rx)
        except ReplayUnavailable as exc:
            return VerifyOutcome(verdict=None, reason=str(exc))
        log.append(experiment_row(step_id, exp))
        return VerifyOutcome(verdict=exp.summary.verdict, replays_used=N + M)

    return verify


def rx_experiment(defn: WorkflowDef, trace: TraceV1, step_id: str, llm: LLMProvider, targets: list[str],
                  kind: str) -> dict[str, Any]:
    """A re-execution test of one step, run even when a patch exists (the origin and upstream experiments)."""
    exp = run_experiment(defn, trace, step_id, llm, N, M, targets, BASE_SEED,
                         intervention=reexecution_test(trace, step_id))
    return experiment_row(step_id, exp, kind=kind)


def upstream_of(trace: TraceV1, step_id: str) -> str | None:
    """The latest earlier step the given step reads from (None when it reads only the task)."""
    step = trace.step(step_id)
    assert step is not None
    order = {s.step_id: i for i, s in enumerate(trace.steps)}
    producers = {split_read(r)[0] for r in step.reads} - {"task"}
    producers = {p for p in producers if p in order}
    return max(producers, key=order.__getitem__) if producers else None


# ---- judges ----------------------------------------------------------------------------------------------------------


def llm_judge_checks(trace: TraceV1, results: list[CheckResult], llm: LLMProvider, model: str) -> dict[str, Any]:
    """The v0 judge prompt plus the results of the kept checks (RQ6 b)."""
    steps = [
        f"{s.step_id} ({s.agent}, {s.kind})\n  received: {json.dumps(s.inputs, default=str)[:600]}\n"
        f"  produced: {json.dumps(s.outputs, default=str)[:600]}"
        for s in trace.steps
    ]
    checks = [f"{r.check_id} on {r.step} ({r.scope}): {r.status.value} {r.message[:160]}" for r in results]
    req = LLMRequest(
        messages=[{"role": "system", "content": JUDGE_CHECKS_PROMPT},
                  {"role": "user", "content": "\n".join(steps) + "\n\nChecks:\n" + "\n".join(checks)}],
        model=model, temperature=0.0, max_tokens=120, json_mode=True, seed=1,
    )
    try:
        text = llm.complete(req).text
    except Exception as exc:  # noqa: BLE001 - a judge failing is reported as no answer, never as a right one
        return {"answer": None, "raw": f"{type(exc).__name__}: {exc}"}
    m = re.search(r'"step_id"\s*:\s*"(s\d)"', text)
    return {"answer": m.group(1) if m else None, "raw": text[:300]}


# ---- one run -------------------------------------------------------------------------------------------------------


def original_run(defn: WorkflowDef, llm: LLMProvider, task: dict[str, Any], fault: str | None) -> tuple[Any, int]:
    inp = {k: task[k] for k in ("message", "email", "order_id")}
    for attempt in (1, 2):  # only infrastructure failures may be re-run (prereg)
        out = run_workflow(defn, inp, llm, fault=make_fault(fault), seed=1)
        infra = out.trace.run.status == "errored" and any(
            k in (s.error or "") for s in out.trace.steps for k in ("unreachable", "too slow", "HTTP 5", "timed out")
        )
        if not infra:
            break
    return out, attempt


def study_run(defn: WorkflowDef, llm: LLMProvider, task: dict[str, Any], fault: str | None, model: str) -> dict[str, Any]:
    """Phase A for one run: ranking, patch-only and patch-or-re-execution investigations, origin and upstream tests."""
    t0 = time.time()
    out, attempt = original_run(defn, llm, task, fault)
    truth = defn.truth()
    results = evaluate_checks(out.trace, defn.checks, truth)
    findings = derive_findings(out.trace, results)
    row: dict[str, Any] = {
        "order_id": task["order_id"], "fault": fault or "none", "status": out.trace.run.status, "attempts": attempt,
        "findings": [f.check_id for f in findings],
        "failed_checks": [r.check_id for r in results if r.status is CheckStatus.FAIL],
        "final_output": out.trace.run.final_output,
        "ground_truth": None if out.fault is None else dataclasses.asdict(out.fault),
    }
    symptom = v0.symptom_of(results)
    row["detected"] = out.trace.run.status == "completed" and symptom is not None
    if fault is None or not row["detected"]:
        row["seconds"] = round(time.time() - t0, 1)
        return row
    assert symptom is not None and out.fault is not None
    origin = out.fault.target_step
    row["symptom"], row["origin"] = symptom, origin
    targets = [r.check_id for r in results if r.scope == "outcome" and r.status is CheckStatus.FAIL]
    row["llm_judge_3b"] = v0.llm_judge(out.trace, llm, model)  # served from the v0 recording
    coverage: list[dict[str, Any]] = []
    for level, draws in v0.subsets(defn, task["order_id"], fault).items():
        for d, kept in enumerate(draws):
            sub = v0.with_checks(defn, kept)
            res = evaluate_checks(out.trace, sub.checks, truth)
            ranked = [h.step_id for h in attribute(out.trace, res, symptom)]
            patch_log: list[dict[str, Any]] = []
            rx_log: list[dict[str, Any]] = []
            inv_p = investigate(ranked, make_verify(sub, out.trace, llm, targets, patch_log, rx=False), N + M, BUDGET)
            inv_x = investigate(ranked, make_verify(sub, out.trace, llm, targets, rx_log, rx=True), N + M, BUDGET)
            top = ranked[0] if ranked else None
            coverage.append({
                "level": level, "draw": d, "kept": kept,
                "origin_check_kept": any(c.step == origin for c in sub.checks if c.scope == "step"),
                "ranking": ranked,
                "answers": {
                    "last_agent": symptom,
                    "earliest_check": v0.earliest_check(out.trace, res, symptom),
                    "granite_rank": top,
                    "granite_verified": inv_p.confirmed_step or top,
                    "granite_verified_rx": inv_x.confirmed_step or top,
                },
                "confirmed": {"patch": inv_p.confirmed_step, "rx": inv_x.confirmed_step},
                "investigation_patch": inv_p.model_dump(mode="json"),
                "investigation_rx": inv_x.model_dump(mode="json"),
                "experiments_patch": patch_log,
                "experiments_rx": rx_log,
            })
    row["coverage"] = coverage
    row["origin_rx"] = rx_experiment(defn, out.trace, origin, llm, targets, "origin_rx")
    up = upstream_of(out.trace, origin)
    row["upstream_rx"] = None if up is None else rx_experiment(defn, out.trace, up, llm, targets, "upstream_rx")
    row["seconds"] = round(time.time() - t0, 1)
    return row


def judge_run(defn: WorkflowDef, llm: LLMProvider, judge: LLMProvider, task: dict[str, Any], row: dict[str, Any],
              judge_model: str) -> None:
    """Phase B for one detected faulty run: the 7B judge on the trace only, and with the 40%/draw-0 checks."""
    out, _ = original_run(defn, llm, task, row["fault"])
    row["llm_judge_7b"] = v0.llm_judge(out.trace, judge, judge_model)
    cell = next(c for c in row["coverage"] if c["level"] == "40" and c["draw"] == 0)
    res = evaluate_checks(out.trace, v0.with_checks(defn, cell["kept"]).checks, defn.truth())
    row["llm_judge_7b_checks40"] = llm_judge_checks(out.trace, res, judge, judge_model)


# ---- metrics -------------------------------------------------------------------------------------------------------


rate = v0.rate


def metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    clean = [r for r in rows if r["fault"] == "none"]
    faulty = [r for r in rows if r["fault"] != "none"]
    detected = [r for r in faulty if r["detected"]]
    out: dict[str, Any] = {
        "runs_completed": rate(sum(r["status"] == "completed" for r in rows), len(rows)),
        "detection": rate(len(detected), len(faulty)),
        "detection_by_fault": {f: rate(sum(r["detected"] for r in faulty if r["fault"] == f),
                                       sum(1 for r in faulty if r["fault"] == f)) for f in FAULTS},
        "clean_runs_with_finding": rate(sum(bool(r["findings"]) for r in clean), len(clean)),
    }
    top1: dict[str, Any] = {}
    trust: dict[str, Any] = {}
    cost: dict[str, Any] = {}
    for level in LEVELS:
        cells = [(r, c) for r in detected for c in r["coverage"] if c["level"] == level]
        top1[level] = {m: rate(sum(c["answers"][m] == r["origin"] for r, c in cells), len(cells)) for m in METHODS}
        top1[level]["by_fault"] = {
            f: {m: rate(sum(c["answers"][m] == r["origin"] for r, c in cells if r["fault"] == f),
                        sum(1 for r, _ in cells if r["fault"] == f)) for m in METHODS} for f in FAULTS}
        trust[level] = {}
        for kind in ("patch", "rx"):
            conf = [(r, c) for r, c in cells if c["confirmed"][kind]]
            right = sum(c["confirmed"][kind] == r["origin"] for r, c in conf)
            unconf = [(r, c) for r, c in cells if not c["confirmed"][kind]]
            trust[level][kind] = {
                "precision": rate(right, len(conf)),
                "coverage": rate(len(conf), len(cells)),
                "wrong_confirmations": len(conf) - right,
                "unconfirmed_rank_right": rate(sum(c["answers"]["granite_rank"] == r["origin"] for r, c in unconf),
                                               len(unconf)),
            }
            key = f"investigation_{kind}"
            cost.setdefault(level, {})[kind] = round(
                sum(c[key]["replays_used"] for _, c in cells) / len(cells), 2) if cells else None
    out["top1"], out["trust"], out["replays_per_investigation"] = top1, trust, cost
    exps = [e for r in detected for c in r["coverage"] for e in c["experiments_rx"] if e["method"] == "reexecute"]
    out["rx_attempts"] = {
        "on_origin": rate(sum(e["verdict"] == "confirmed" for e in exps if e["step_id"] == _origin(rows, e)),
                          sum(1 for e in exps if e["step_id"] == _origin(rows, e))),
    }
    o = [r["origin_rx"] for r in detected if r.get("origin_rx")]
    u = [r["upstream_rx"] for r in detected if r.get("upstream_rx")]
    out["origin_rx_confirms"] = rate(sum(e["verdict"] == Verdict.CONFIRMED.value for e in o), len(o))
    out["upstream_rx_confirms"] = rate(sum(e["verdict"] == Verdict.CONFIRMED.value for e in u), len(u))
    out["upstream_rx_verdicts"] = {v: sum(e["verdict"] == v for e in u) for v in ("confirmed", "inconclusive", "error")}
    out["origin_rx_by_fault"] = {f: rate(sum(r["origin_rx"]["verdict"] == "confirmed" for r in detected
                                             if r["fault"] == f and r.get("origin_rx")),
                                         sum(1 for r in detected if r["fault"] == f and r.get("origin_rx")))
                                 for f in FAULTS}
    out["llm_judge_3b_top1"] = rate(sum((r.get("llm_judge_3b") or {}).get("answer") == r["origin"] for r in detected),
                                    len(detected))
    judged = [r for r in detected if r.get("llm_judge_7b")]
    out["llm_judge_7b_top1"] = rate(sum(r["llm_judge_7b"]["answer"] == r["origin"] for r in judged), len(judged))
    out["llm_judge_7b_checks40_top1"] = rate(
        sum(r["llm_judge_7b_checks40"]["answer"] == r["origin"] for r in judged), len(judged))
    cells40 = [next(c for c in r["coverage"] if c["level"] == "40" and c["draw"] == 0) for r in judged]
    out["granite_rank_40_draw0_same_runs"] = rate(
        sum(c["answers"]["granite_rank"] == r["origin"] for r, c in zip(judged, cells40, strict=True)), len(judged))
    return out


def _origin(rows: list[dict[str, Any]], e: dict[str, Any]) -> str | None:
    return e.get("_origin")


def tag_origins(rows: list[dict[str, Any]]) -> None:
    """Attach each run's origin to its re-execution attempts (used by the metric above, never by the method)."""
    for r in rows:
        for c in r.get("coverage", []):
            for e in c["experiments_rx"]:
                e["_origin"] = r["origin"]


# ---- report --------------------------------------------------------------------------------------------------------


def markdown(meta: dict[str, Any], rows: list[dict[str, Any]], m: dict[str, Any]) -> str:
    def cell(x: dict[str, Any]) -> str:
        if not x["n"]:
            return "n/a"
        return f"{x['k']}/{x['n']} ({x['rate']:.0%}, {x['ci95'][0]:.0%}-{x['ci95'][1]:.0%})"

    lines = [
        f"# Benchmark v1, Refund Desk ({meta['date']})", "",
        (f"Protocol: `research/eval/prereg-v3.md` (SHA-256 `{meta['prereg_sha256'][:16]}`). Models {meta['model']} "
         f"(workflow) and {meta['judge_model']} (judge). HEAD `{meta['git_head'][:10]}`, working tree dirty: "
         f"{meta['git_dirty']} (source files are pinned by SHA-256 in the JSON). Mode: {meta['mode']}."), "",
        "| Metric | Result |", "|---|---|",
        f"| Runs completed | {cell(m['runs_completed'])} |",
        f"| Faulty runs detected | {cell(m['detection'])} |",
        f"| Clean runs with a finding | {cell(m['clean_runs_with_finding'])} |", "",
        "## Top-1 attribution by step-check coverage", "",
        "| Method | 100% | 60% | 40% |", "|---|---|---|---|",
        *[f"| {meth} | " + " | ".join(cell(m["top1"][lv][meth]) for lv in LEVELS) + " |" for meth in METHODS], "",
        "## Verification as a trust label", "",
        "| Level | Verification | Precision of confirmed answers | Runs with a confirmed answer | Wrong confirmations | "
        "Mean replays per investigation |", "|---|---|---|---|---|---|",
    ]
    for lv in LEVELS:
        for kind, name in (("patch", "patch only (v0)"), ("rx", "patch or re-execution")):
            t = m["trust"][lv][kind]
            lines.append(f"| {lv}% | {name} | {cell(t['precision'])} | {cell(t['coverage'])} | "
                         f"{t['wrong_confirmations']} | {m['replays_per_investigation'][lv][kind]} |")
    lines += [
        "", "## Re-execution tests at 100% coverage", "",
        "| Test | Confirmed |", "|---|---|",
        f"| On the true origin | {cell(m['origin_rx_confirms'])} |",
        *[f"| On the true origin, {f} | {cell(x)} |" for f, x in m["origin_rx_by_fault"].items()],
        f"| On the innocent step the origin reads from (should be 0) | {cell(m['upstream_rx_confirms'])} |",
        f"| Upstream verdicts | {m['upstream_rx_verdicts']} |", "",
        "## Judges", "",
        "| Judge | Top-1 |", "|---|---|",
        f"| llama3.2:3b, trace only (v0 recording) | {cell(m['llm_judge_3b_top1'])} |",
        f"| {meta['judge_model']}, trace only | {cell(m['llm_judge_7b_top1'])} |",
        f"| {meta['judge_model']}, trace plus the 40% draw-0 checks | {cell(m['llm_judge_7b_checks40_top1'])} |",
        f"| granite_rank on the same 40% draw-0 cells | {cell(m['granite_rank_40_draw0_same_runs'])} |",
        "", "## Per run", "",
        "| Order | Fault | Detected | Origin | Rank (40%, d0) | Verified rx (40%, d0) | Origin rx | Upstream rx | 7B judge |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        c = next((c for c in r.get("coverage", []) if c["level"] == "40" and c["draw"] == 0), None)
        lines.append(
            f"| {r['order_id']} | {r['fault']} | {r['detected']} | {r.get('origin', '')} | "
            f"{c['answers']['granite_rank'] if c else ''} | {c['answers']['granite_verified_rx'] if c else ''} | "
            f"{(r.get('origin_rx') or {}).get('verdict', '')} | {(r.get('upstream_rx') or {}).get('verdict', '')} | "
            f"{(r.get('llm_judge_7b') or {}).get('answer', '')} |")
    return "\n".join(lines) + "\n"


# ---- main ----------------------------------------------------------------------------------------------------------


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--judge-model", default=JUDGE_MODEL)
    ap.add_argument("--tasks", type=int, default=10)
    ap.add_argument("--offline", action="store_true", help="use only saved answers (no model needed)")
    ap.add_argument("--cassette", default=str(ROOT / "data" / "cassettes" / "refund_desk_v1.json"))
    ap.add_argument("--skip-judge", action="store_true", help="phase A only")
    args = ap.parse_args()
    store = default_store()
    defn = build_workflow(store, args.model)
    cassette = Cassette(args.cassette)
    llm: LLMProvider = RecordedProvider(cassette) if args.offline else RecordingProvider(
        OllamaProvider(timeout=240.0), cassette, reuse=True)
    judge: LLMProvider = RecordedProvider(cassette) if args.offline else RecordingProvider(
        OllamaProvider(timeout=900.0), cassette, reuse=True)
    tasks = [t for t in store.example_tasks(12) if "(delivered)" in t["label"]][: args.tasks]
    out_json = HERE / "results" / f"{DATE}_benchmark-v1{'-offline' if args.offline else ''}.json"
    state = json.loads(out_json.read_text("utf-8")) if out_json.exists() else {"rows": []}
    done = {(r["order_id"], r["fault"]) for r in state["rows"]}
    meta = {"date": DATE, "model": args.model, "judge_model": args.judge_model,
            "mode": "recorded" if args.offline else "live",
            "prereg_sha256": v0.sha256_file(HERE / "prereg-v3.md"), "git_head": v0.git("rev-parse", "HEAD"),
            "git_dirty": bool(v0.git("status", "--porcelain")),
            "source_sha256": {**v0.source_hashes(), **{
                str(p.relative_to(ROOT)).replace("\\", "/"): v0.sha256_file(p)
                for p in sorted((ROOT / "research" / "eval").glob("*.py")) + sorted((ROOT / "research" / "eval").glob("*.md"))}},
            "n_tasks": len(tasks), "faults": FAULTS, "levels": LEVELS, "draws": v0.DRAWS, "n": N, "m": M,
            "budget": BUDGET}

    def save() -> None:
        tag_origins(state["rows"])
        state.update(meta=meta, metrics=metrics(state["rows"]))
        out_json.write_text(json.dumps(state, indent=1, default=str), "utf-8")

    t0 = time.time()
    for task in tasks:  # phase A
        for fault in [None, *FAULTS]:
            if (task["order_id"], fault or "none") in done:
                continue
            row = study_run(defn, llm, task, fault, args.model)
            state["rows"].append(row)
            save()
            c = next((c for c in row.get("coverage", []) if c["level"] == "40" and c["draw"] == 0), None)
            print(f"[A {time.time() - t0:6.0f}s] {task['order_id']} {row['fault']:13} detected={row['detected']} "
                  f"rank40={c['answers']['granite_rank'] if c else '-'} rx40={c['answers']['granite_verified_rx'] if c else '-'} "
                  f"origin_rx={(row.get('origin_rx') or {}).get('verdict', '-')} "
                  f"upstream_rx={(row.get('upstream_rx') or {}).get('verdict', '-')} ({row['seconds']}s)", flush=True)
    if not args.skip_judge:  # phase B
        by_task = {t["order_id"]: t for t in tasks}
        for row in state["rows"]:
            if row["fault"] == "none" or not row["detected"] or row.get("llm_judge_7b"):
                continue
            judge_run(defn, llm, judge, by_task[row["order_id"]], row, args.judge_model)
            save()
            print(f"[B {time.time() - t0:6.0f}s] {row['order_id']} {row['fault']:13} origin={row['origin']} "
                  f"7b={row['llm_judge_7b']['answer']} 7b+checks={row['llm_judge_7b_checks40']['answer']}", flush=True)
    save()
    out_json.with_suffix(".md").write_text(markdown(meta, state["rows"], state["metrics"]), "utf-8")
    print(json.dumps(state["metrics"], indent=1, default=str))


if __name__ == "__main__":
    main()
