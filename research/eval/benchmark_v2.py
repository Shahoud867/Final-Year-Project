"""Benchmark v2 (pre-registration v4): two workflows, two runtimes, 128 runs, recorded answers only.

    python research/eval/benchmark_v2.py --out research/eval/results

Populations (prereg-v4.md): A Refund Desk on Granite's runner, B Refund Desk on LangGraph (clean runs executed by
LangGraph and imported; faulty runs executed node by node by Granite's runner), C Math Crew. Everything goes through
the real API in-process, in recorded mode, so the numbers are what the product does. Writes
``<date>_benchmark-v2.json`` (every run) and ``<date>_benchmark-v2.md`` (the tables).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import tempfile
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PREREG = ROOT / "research" / "eval" / "prereg-v4.md"
REFUND_FAULTS = ["none", "stale_price", "dropped_item", "handoff_drift"]
MATH_FAULTS = ["none", "wrong_operator", "calculator_drift", "handoff_drift"]
PINNED = ["packages/granite_core/granite_core/attribution.py", "packages/granite_core/granite_core/verification.py",
          "packages/granite_core/granite_core/experiment.py", "workflows/math_crew/math_crew/definition.py",
          "workflows/refund_desk_langgraph/refund_desk_langgraph/graph.py", "packages/granite_sdk/granite_sdk/langgraph.py",
          "data/cassettes/math_crew_v1.json", "data/cassettes/refund_desk_v1.json"]


def sha(path: Path) -> str:
    """SHA-256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wilson(k: int, n: int) -> str:
    """``k/n (p%, lo%-hi%)`` with a Wilson 95% interval."""
    if n == 0:
        return "0/0"
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{k}/{n} ({p:.0%}, {max(0, c - h):.0%}-{min(1, c + h):.0%})"


def score(client: Any, run: dict[str, Any], investigate: bool) -> dict[str, Any]:
    """Detection, top-1, the earliest failing step check, and (optionally) what Investigate confirms."""
    order = [s["step_id"] for s in (run.get("trace") or {}).get("steps", [])]
    failed_steps = [c["step"] for c in run["check_results"] if c["scope"] == "step" and c["status"] == "fail"]
    earliest = next((s for s in order if s in failed_steps), None)
    out: dict[str, Any] = {"status": run["status"], "findings": len(run["findings"]), "earliest_check": earliest,
                           "final_output": (run.get("trace") or {}).get("run", {}).get("final_output"),
                           "top1": None, "confirmed": None, "replays": 0, "unrecorded": 0}
    if not run["findings"]:
        return out
    fid = run["findings"][0]["id"]
    detail = client.get(f"/api/findings/{fid}").json()
    out["top1"] = detail["hypotheses"][0]["step_id"] if detail["hypotheses"] else None
    if investigate and "verify" in detail["allowed_actions"]:
        r = client.post(f"/api/findings/{fid}/investigations", json={"mode": "recorded"})
        if r.status_code == 202:
            inv = client.get(f"/api/investigations/{r.json()['investigation_id']}").json()
            out["confirmed"], out["replays"] = inv["confirmed_step"], inv["replays_used"]
            after = client.get(f"/api/findings/{fid}").json()
            out["unrecorded"] = sum("not in the recording" in (e.get("summary") or {}).get("explanation", "")
                                    for e in after["experiments"])
    return out


def main() -> int:
    """Run the three populations and write the results."""
    from fastapi.testclient import TestClient
    from granite_api.config import Settings
    from granite_api.main import create_app
    from granite_core.llm import Cassette, RecordedProvider
    from refund_desk import default_store
    from refund_desk_langgraph import run_with_langgraph

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=ROOT / "research" / "eval" / "results")
    ap.add_argument("--math-tasks", type=int, default=12)
    a = ap.parse_args()
    db = Path(tempfile.mkdtemp()) / "bench.db"
    cassette = ROOT / "data" / "cassettes" / "refund_desk_v1.json"
    settings = replace(Settings.from_env(), db_url=f"sqlite:///{db.as_posix()}", llm_mode="recorded", jobs_inline=True,
                       rate_limit_per_minute=0, cassette_path=cassette)
    rows: list[dict[str, Any]] = []
    with TestClient(create_app(settings)) as client:
        refund_tasks = [t for t in default_store().example_tasks(12) if "(delivered)" in t["label"]][:10]
        math_tasks = client.get("/api/workflows/math_crew/examples").json()[: a.math_tasks]
        for t in refund_tasks:
            task = {k: t[k] for k in ("message", "email", "order_id")}
            for fault in REFUND_FAULTS:
                for pop, wf in (("A", "refund_desk"), ("B", "refund_desk_langgraph")):
                    if pop == "B" and fault == "none":  # executed by LangGraph itself, then imported
                        trace = run_with_langgraph(task, RecordedProvider(Cassette(cassette)), seed=1)
                        imp = client.post("/api/imports", json={"format": "granite", "document": trace.model_dump(mode="json")})
                        run = client.get(f"/api/runs/{imp.json()['run_id']}").json()
                    else:
                        r = client.post("/api/runs", json={"workflow": wf, "task_input": task, "fault": None if fault == "none" else fault, "mode": "recorded"})
                        run = client.get(f"/api/runs/{r.json()['run_id']}").json()
                    rows.append({"population": pop, "task": t["order_id"], "fault": fault,
                                 "target": {"stale_price": "s2", "dropped_item": "s1", "handoff_drift": "s4"}.get(fault),
                                 **score(client, run, investigate=True)})
        for t in math_tasks:
            for fault in MATH_FAULTS:
                r = client.post("/api/runs", json={"workflow": "math_crew", "task_input": {"problem_id": t["problem_id"]},
                                                  "fault": None if fault == "none" else fault, "mode": "recorded"})
                run = client.get(f"/api/runs/{r.json()['run_id']}").json()
                rows.append({"population": "C", "task": t["problem_id"], "fault": fault,
                             "target": {"wrong_operator": "s2", "calculator_drift": "s3", "handoff_drift": "s4"}.get(fault),
                             **score(client, run, investigate=True)})
            print(f"math {t['problem_id']} done", flush=True)
    stamp = datetime.now(UTC).date().isoformat()
    a.out.mkdir(parents=True, exist_ok=True)
    doc = {"protocol": "prereg-v4.md", "protocol_sha256": sha(PREREG), "date": stamp, "mode": "recorded",
           "sources": {p: sha(ROOT / p) for p in PINNED}, "rows": rows}
    (a.out / f"{stamp}_benchmark-v2.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    (a.out / f"{stamp}_benchmark-v2.md").write_text(report(doc), encoding="utf-8")
    print(report(doc))
    return 0


def report(doc: dict[str, Any]) -> str:
    """The tables of the results file."""
    rows = doc["rows"]
    by = {p: [r for r in rows if r["population"] == p] for p in "ABC"}
    lines = [f"# Benchmark v2 ({doc['date']})", "",
             (f"Protocol: `research/eval/prereg-v4.md` (SHA-256 `{doc['protocol_sha256'][:16]}`). Recorded answers of "
              "llama3.2:3b only; every check kept; Investigate with N = 5, M = 2, budget 21."), "",
             "| Population | Runs | Completed | Clean runs flagged | Faulty runs detected | Top-1 = planted step | Earliest failing check = planted step | Confirmed | Confirmed and right | Replays without a recorded answer |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    clean_ok = {r["task"] for r in by["C"] if r["fault"] == "none" and r["findings"] == 0 and r["status"] == "completed"}
    for p, label in (("A", "A Refund Desk, Granite runner"), ("B", "B Refund Desk, LangGraph"), ("C", "C Math Crew (all)"),
                     ("C*", "C Math Crew, problems whose clean run passed")):
        rs = by[p[0]] if p != "C*" else [r for r in by["C"] if r["task"] in clean_ok]
        clean = [r for r in rs if r["fault"] == "none"]
        faulty = [r for r in rs if r["fault"] != "none"]
        detected = [r for r in faulty if r["findings"]]
        conf = [r for r in detected if r["confirmed"]]
        lines.append(f"| {label} | {len(rs)} | {sum(r['status'] == 'completed' for r in rs)} | "
                     f"{wilson(sum(r['findings'] > 0 for r in clean), len(clean))} | {wilson(len(detected), len(faulty))} | "
                     f"{wilson(sum(r['top1'] == r['target'] for r in detected), len(detected))} | "
                     f"{wilson(sum(r['earliest_check'] == r['target'] for r in detected), len(detected))} | "
                     f"{len(conf)} | {wilson(sum(r['confirmed'] == r['target'] for r in conf), len(conf))} | "
                     f"{sum(r['unrecorded'] for r in rs)} |")
    same = sum(1 for x in by["A"] for y in by["B"] if (x["task"], x["fault"]) == (y["task"], y["fault"])
               and x["final_output"] == y["final_output"] and x["findings"] == y["findings"] and x["top1"] == y["top1"]
               and x["confirmed"] == y["confirmed"])
    lines += ["", f"E12, A and B identical run for run (final output, finding, top-1, confirmed step): {same}/{len(by['A'])}",
              "", "## Natural Math Crew failures (clean runs, exploratory)", "",
              "| Problem | Status | Finding | Top-1 | Confirmed |", "|---|---|---|---|---|"]
    for r in [r for r in by["C"] if r["fault"] == "none"]:
        lines.append(f"| {r['task']} | {r['status']} | {'yes' if r['findings'] else 'no'} | {r['top1'] or ''} | {r['confirmed'] or ''} |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main())
