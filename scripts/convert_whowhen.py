"""Convert the Who&When benchmark into Granite Trace v1 files and a separate label file (F10, FYP-2 study E3).

    python scripts/convert_whowhen.py --out <folder>        # reads data/raw/whowhen_full/Who&When
    python scripts/convert_whowhen.py --out <folder> --post http://127.0.0.1:8000   # also import each log

Writes ``<folder>/traces/<split>-<file>.json`` (one trace each), ``<folder>/labels.jsonl`` (the human labels, kept
apart from the traces so an analysis can never read them) and ``<folder>/summary.json``. Needs granite_core and
granite_connectors (installed, or on PYTHONPATH). The dataset is MIT-licensed; see data/datasets.md.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT / "data" / "raw" / "whowhen_full" / "Who&When"


def main() -> int:
    """Convert every log; return 1 if any could not be converted."""
    from granite_connectors.whowhen import convert

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=DEFAULT_SRC)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--post", default="", help="base URL of a Granite server to import each log into")
    a = ap.parse_args()
    (a.out / "traces").mkdir(parents=True, exist_ok=True)
    done, failed, imported = 0, [], 0
    with open(a.out / "labels.jsonl", "w", encoding="utf-8") as labels:
        for split in sorted(p for p in a.src.iterdir() if p.is_dir()):
            for f in sorted(split.glob("*.json"), key=lambda p: (len(p.stem), p.stem)):
                record = json.loads(f.read_text(encoding="utf-8"))
                try:
                    case = convert(record, split.name)
                except ValueError as exc:
                    failed.append(f"{split.name}/{f.name}: {exc}")
                    continue
                name = f"{split.name}-{f.stem}"
                (a.out / "traces" / f"{name}.json").write_text(case.trace.model_dump_json(), encoding="utf-8")
                labels.write(json.dumps({"trace": name, **case.label.model_dump()}) + "\n")
                done += 1
                if a.post:
                    body = json.dumps({"format": "whowhen", "document": record, "source": split.name}).encode()
                    req = urllib.request.Request(a.post.rstrip("/") + "/api/imports", data=body, method="POST",
                                                 headers={"Content-Type": "application/json"})
                    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 - the user names the server
                        imported += resp.status == 201
    summary = {"converted": done, "failed": failed, "imported": imported, "source": str(a.src)}
    (a.out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
