"""Recompute benchmark v1's metrics and Markdown summary from the stored per-run rows (no model call, no re-run).

    python research/eval/summarize_v1.py

The live harness computes the metrics as it goes; this script recomputes them with the current metric code (for
example after detection-by-fault was added on 2026-12-02) and records that it did so in the results' ``meta``. The
rows themselves are never changed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import benchmark_v1 as v1  # noqa: E402


def main() -> None:
    path = HERE / "results" / f"{v1.DATE}_benchmark-v1.json"
    state = json.loads(path.read_text("utf-8"))
    v1.tag_origins(state["rows"])
    state["metrics"] = v1.metrics(state["rows"])
    state["meta"]["post_processed"] = (
        "metrics recomputed from the stored rows by research/eval/summarize_v1.py; rows unchanged"
    )
    path.write_text(json.dumps(state, indent=1, default=str), "utf-8")
    path.with_suffix(".md").write_text(v1.markdown(state["meta"], state["rows"], state["metrics"]), "utf-8")
    print(json.dumps({k: state["metrics"][k] for k in ("detection", "llm_judge_7b_top1",
                                                         "llm_judge_7b_checks40_top1",
                                                         "granite_rank_40_draw0_same_runs")}, indent=1))


if __name__ == "__main__":
    main()
