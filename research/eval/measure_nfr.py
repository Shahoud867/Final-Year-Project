"""Measure the performance requirements NFR-01 and NFR-02 (master plan section 31, week 13) on this machine.

    python research/eval/measure_nfr.py --out research/eval/results

NFR-01: checks and attribution for a run of up to 50 steps complete with a 95th percentile of at most 2 seconds.
    Measured on a synthetic 50-step chain (each step adds one to the previous step's value; a fault adds one more at
    step 10; a step check on every fifth step and one outcome check), 200 repetitions of evaluate_checks,
    derive_findings and attribute, the three functions the API calls after every run.
NFR-02: a VR-1 verification (N = 5, M = 2) completes within 3 minutes with a hosted model. Measured here in recorded
    mode only, through the real API in-process (Refund Desk, stale price, the first-ranked suspect), which shows
    Granite's own overhead; the time with a hosted model adds about seven model calls per replay.

Writes ``<date>_nfr-measurements.json`` and ``.md``. NFR-03 (page load) is measured by ``measure_fcp.mjs``.
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import tempfile
import time
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def p95(xs: list[float]) -> float:
    """95th percentile (nearest rank)."""
    s = sorted(xs)
    return s[max(0, round(0.95 * len(s)) - 1)]


def nfr01(repeats: int) -> dict[str, Any]:
    """Checks, findings and attribution on a 50-step trace."""
    from granite_core.attribution import attribute
    from granite_core.checks import CheckDef, derive_findings, evaluate_checks
    from granite_core.runner import (
        FaultRecord,
        StepContext,
        StepDef,
        WorkflowDef,
        run_workflow,
    )

    def add_one(prev: str):  # type: ignore[no-untyped-def]
        def fn(ctx: StepContext) -> dict[str, Any]:
            return {"n": ctx.inputs[prev] + 1}
        return fn

    steps = [StepDef("s1", "A1", "code", "start", ["task.n"], add_one("task.n"))]
    steps += [StepDef(f"s{i}", f"A{i}", "code", "add one", [f"s{i - 1}.n"], add_one(f"s{i - 1}.n")) for i in range(2, 51)]
    checks = [CheckDef(id=f"CT-{i}", name=f"step {i}", scope="step", step=f"s{i}", expression=f"s{i}.n == s{i - 1}.n + 1")
              for i in range(5, 51, 5)]
    checks.append(CheckDef(id="CHK-OUT", name="outcome", scope="outcome", step="s50", expression="s50.n == task.n + 50"))
    defn = WorkflowDef(key="chain50", title="Chain", steps=steps, checks=checks, repairs={}, truth=dict)

    class Bump:
        fault_type, target_step = "bump", "s10"

        def apply(self, outputs: dict[str, Any], inputs: dict[str, Any]) -> tuple[dict[str, Any], FaultRecord]:
            return {"n": outputs["n"] + 1}, FaultRecord("bump", "s10", "n", outputs["n"], outputs["n"] + 1)

    trace = run_workflow(defn, {"n": 0}, None, fault=Bump()).trace
    times, top = [], None
    for _ in range(repeats):
        t = time.perf_counter()
        results = evaluate_checks(trace, defn.checks, defn.truth)
        findings = derive_findings(trace, results)
        hyps = attribute(trace, results, findings[0].symptom_step)
        times.append(time.perf_counter() - t)
        top = hyps[0].step_id if hyps else None
    return {"steps": len(trace.steps), "checks": len(checks), "repeats": repeats, "findings": len(findings),
            "top1": top, "p50_ms": round(statistics.median(times) * 1000, 2), "p95_ms": round(p95(times) * 1000, 2),
            "max_ms": round(max(times) * 1000, 2), "target_p95_ms": 2000}


def nfr02(repeats: int) -> dict[str, Any]:
    """Wall time of a VR-1 experiment (N = 5, M = 2) through the API in recorded mode."""
    from fastapi.testclient import TestClient
    from granite_api.config import Settings
    from granite_api.main import create_app

    db = Path(tempfile.mkdtemp()) / "nfr.db"
    settings = replace(Settings.from_env(), db_url=f"sqlite:///{db.as_posix()}", llm_mode="recorded",
                       jobs_inline=True, rate_limit_per_minute=0)
    times, verdicts = [], []
    with TestClient(create_app(settings)) as client:
        examples = [t for t in client.get("/api/workflows/refund_desk/examples").json() if "(delivered)" in t["label"]]
        for t in examples[:repeats]:
            task = {k: t[k] for k in ("message", "email", "order_id")}
            run = client.post("/api/runs", json={"workflow": "refund_desk", "task_input": task,
                                                 "fault": "stale_price", "mode": "recorded"}).json()
            run = client.get(f"/api/runs/{run['run_id']}").json()
            finding = client.get(f"/api/findings/{run['findings'][0]['id']}").json()
            hyp = finding["hypotheses"][0]["id"]
            start = time.perf_counter()
            exp = client.post(f"/api/hypotheses/{hyp}/experiments", json={"mode": "recorded"}).json()
            exp = client.get(f"/api/experiments/{exp['experiment_id']}").json()
            times.append(time.perf_counter() - start)
            verdicts.append(exp.get("verdict"))
    return {"experiments": len(times), "mode": "recorded", "n": 5, "m": 2, "verdicts": verdicts,
            "p50_s": round(statistics.median(times), 3), "max_s": round(max(times), 3), "target_s_hosted": 180}


def main() -> int:
    """Run both measurements and write the results."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "research" / "eval" / "results")
    ap.add_argument("--repeats", type=int, default=200)
    a = ap.parse_args()
    doc = {"date": datetime.now(UTC).date().isoformat(), "machine": f"{platform.system()} {platform.release()}, "
           f"{platform.processor() or platform.machine()}, Python {platform.python_version()}",
           "nfr01": nfr01(a.repeats), "nfr02": nfr02(10)}
    a.out.mkdir(parents=True, exist_ok=True)
    stem = a.out / f"{doc['date']}_nfr-measurements"
    stem.with_suffix(".json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    n1, n2 = doc["nfr01"], doc["nfr02"]
    md = [f"# Performance measurements ({doc['date']})", "",
          f"Machine: {doc['machine']}. Script: `research/eval/measure_nfr.py`; raw values in the JSON beside this file.", "",
          "| Requirement | Target | Measured | Met? |", "|---|---|---|---|",
          (f"| NFR-01 checks, findings and attribution, {n1['steps']}-step trace, {n1['checks']} checks, {n1['repeats']} repetitions "
          f"| p95 at most 2 s | p50 {n1['p50_ms']} ms, p95 {n1['p95_ms']} ms, max {n1['max_ms']} ms (top suspect {n1['top1']}) "
          f"| {'Yes' if n1['p95_ms'] <= 2000 else 'No'} |"),
          (f"| NFR-02 VR-1 experiment, N = 5, M = 2, recorded mode, {n2['experiments']} experiments | within 3 min with a hosted model "
          f"| p50 {n2['p50_s']} s, max {n2['max_s']} s | Granite's own overhead only; not measured with a hosted model |"), ""]
    if n1["top1"] != "s10":
        md += [("**Found while measuring (not a timing result).** The fault is at s10 and its step check fails, yet the "
               f"ranking put {n1['top1']} first. The provenance score decays by 0.9 per step of distance, so a failed "
               "step check (weight 0.8) more than about 14 steps upstream of the symptom scores below an unchecked step "
               "(weight 0.2) next to it. Refund Desk and Math Crew have 4 to 5 steps, so the benchmarks never reach this "
               "case; long workflows need the ranking to put any failed step check above unchecked steps (FYP-2)."), ""]
    stem.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
