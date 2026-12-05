"""Build data/seed/gsm8k_v1: the pinned GSM8K problems the Math Crew workflow uses as its source of truth (F11).

    python scripts/build_gsm8k_snapshot.py        # needs pandas and pyarrow to read data/raw/gsm8k/test.parquet

Selection rule (deterministic): GSM8K test problems in file order whose final answer is a whole number and whose
reference solution has at most three calculation steps (``<<...>>`` annotations), first 30. Short problems keep the
recorded answers small and give a 3B model a fair chance, so its natural mistakes are mistakes and not overload.
GSM8K is MIT-licensed (github.com/openai/grade-school-math); see data/datasets.md.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "gsm8k" / "test.parquet"
OUT = ROOT / "data" / "seed" / "gsm8k_v1"
COUNT, MAX_STEPS = 30, 3


def main() -> int:
    """Write problems.json and README.md; return 0."""
    import pandas as pd

    df = pd.read_parquet(SRC)
    picked = []
    for i, row in df.iterrows():
        solution = str(row["answer"])
        final = solution.rsplit("####", 1)[-1].strip().replace(",", "")
        if not re.fullmatch(r"-?\d+", final) or solution.count("<<") > MAX_STEPS:
            continue
        picked.append({"id": f"gsm8k-test-{int(i):04d}", "question": str(row["question"]).strip(), "answer": int(final),
                       "solution": solution})
        if len(picked) == COUNT:
            break
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "problems.json").write_text(json.dumps(picked, indent=1, ensure_ascii=False), encoding="utf-8")
    digest = hashlib.sha256(SRC.read_bytes()).hexdigest()
    (OUT / "README.md").write_text(
        "# gsm8k_v1 (truth snapshot)\n\n"
        f"{len(picked)} grade-school maths problems from the GSM8K test split, used by the Math Crew workflow as its "
        "source of truth (the reference answer of each problem).\n\n"
        f"- selection rule and rebuild command: `scripts/build_gsm8k_snapshot.py` (whole-number answers, at most "
        f"{MAX_STEPS} calculation steps, first {COUNT} in file order)\n"
        "- source: GSM8K (OpenAI, 2021), MIT licence (github.com/openai/grade-school-math); modified only by "
        "selecting a subset\n"
        f"- source file `data/raw/gsm8k/test.parquet`, SHA-256 `{digest}`\n", encoding="utf-8")
    print(f"wrote {len(picked)} problems to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
