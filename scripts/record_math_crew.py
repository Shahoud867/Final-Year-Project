"""Record real model answers for the Math Crew (F11) into data/cassettes/math_crew_v1.json.

    python scripts/record_math_crew.py --tasks 10            # needs Ollama with llama3.2:3b on 127.0.0.1:11434

Drives the real API in-process, in live mode with recording on: for each of the first ``--tasks`` problems it runs
the workflow clean and with each fault, then investigates every finding. The cassette therefore holds every answer
the recorded demo, the tests and the benchmark replay without a model. Answers already in the cassette are reused,
so the script can be stopped and started again. Progress is printed as one JSON line per run.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASSETTE = ROOT / "data" / "cassettes" / "math_crew_v1.json"


def main() -> int:
    """Record; return 1 if a run could not finish."""
    from fastapi.testclient import TestClient
    from granite_api.config import Settings
    from granite_api.main import create_app

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tasks", type=int, default=10)
    ap.add_argument("--faults", default="none,wrong_operator,calculator_drift,handoff_drift")
    ap.add_argument("--no-investigate", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated problem ids instead of the first --tasks")
    a = ap.parse_args()
    db = Path(tempfile.mkdtemp()) / "record.db"
    settings = replace(Settings.from_env(), db_url=f"sqlite:///{db.as_posix()}", llm_mode="live", record_live=True,
                       cassette_path=CASSETTE.with_name("refund_desk_v1.json"), jobs_inline=True,
                       rate_limit_per_minute=0)
    failures = 0
    with TestClient(create_app(settings)) as client:
        tasks = client.get("/api/workflows/math_crew/examples").json()
        tasks = [t for t in tasks if t["problem_id"] in a.only.split(",")] if a.only else tasks[: a.tasks]
        for task in tasks:
            for fault in a.faults.split(","):
                started = time.monotonic()
                body = {"workflow": "math_crew", "task_input": {"problem_id": task["problem_id"]},
                        "fault": None if fault == "none" else fault, "mode": "live"}
                r = client.post("/api/runs", json=body)
                run = client.get(f"/api/runs/{r.json()['run_id']}").json()
                line = {"problem": task["problem_id"], "fault": fault, "status": run["status"],
                        "findings": len(run["findings"]), "error": run["error"][:120]}
                failures += run["status"] != "completed"
                if not a.no_investigate:
                    for f in run["findings"]:
                        inv = client.post(f"/api/findings/{f['id']}/investigations", json={"mode": "live"})
                        if inv.status_code == 202:
                            got = client.get(f"/api/investigations/{inv.json()['investigation_id']}").json()
                            line.setdefault("investigations", []).append(
                                {"outcome": got["outcome"], "step": got["confirmed_step"],
                                 "replays": got["replays_used"]})
                line["seconds"] = round(time.monotonic() - started)
                print(json.dumps(line), flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
