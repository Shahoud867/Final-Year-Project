"""Convert the generated design diagrams (docs/diagrams/*.svg) to vector PDF for the LaTeX report.

pdflatex cannot include SVG. Run this after scripts/build_design_pack.py so the report shows the current diagrams.
Usage: python scripts/build_report_figures.py
Needs Google Chrome (headless print) and PyMuPDF (to check that each figure is one page).
"""
import re
import subprocess
import tempfile
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "diagrams"
OUT = ROOT / "docs" / "report" / "figures"
CHROME = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")


def main() -> None:
    svgs = sorted(SRC.glob("*.svg"))
    with tempfile.TemporaryDirectory() as tmp:
        for svg in svgs:
            text = svg.read_text(encoding="utf-8")
            size = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text)
            if not size:
                raise SystemExit(f"{svg.name}: no viewBox")
            w, h = size.groups()
            html = Path(tmp) / f"{svg.stem}.html"
            html.write_text(
                f"<!doctype html><meta charset='utf-8'><style>@page{{size:{w}px {h}px;margin:0}}"
                f"html,body{{margin:0;background:#fff}}svg{{display:block;width:{w}px;height:{h}px}}</style>{text}",
                encoding="utf-8")
            pdf = OUT / f"{svg.stem}.pdf"
            subprocess.run([str(CHROME), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            f"--print-to-pdf={pdf}", html.as_uri()],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            pages = len(pymupdf.open(pdf))
            if pages != 1:
                raise SystemExit(f"{pdf.name}: {pages} pages, expected 1")
    print(f"{len(svgs)} figures written to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
