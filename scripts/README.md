# scripts

Repository tooling. Python 3, standard library only.

| Script | Purpose |
|---|---|
| `check_links.py` | fails on broken relative links in Markdown and HTML; known accepted exceptions are listed in `linkcheck-allowlist.txt` |
| `check_workspace.py` | enforces the naming convention, the top-level folder set and required READMEs |
| `check_cassette_prompts.py` | fails when the recorded cassette no longer matches the prompts in the code (D-10); `--write` stamps the current prompts into the cassette after re-recording |
| `build_report_figures.py` | converts the generated design diagrams to PDF for the LaTeX report (needs Chrome and PyMuPDF) |
| `build_slides.py` | builds the FYP-1 Final slides from `scripts/slides/deck.py`: PowerPoint deck, animated SVGs, offline HTML deck and speaker script (Windows; needs python-pptx, lxml and Pillow) |
| `export_slides.ps1` | uses PowerPoint to export the slides as PDF and video and to step through the slide show as a check |
| `convert_whowhen.py` | converts the Who&When logs to Granite Trace v1 files and a separate label file (FYP-2 study E3); `--post` imports them into a server |
| `build_gsm8k_snapshot.py` | builds `data/seed/gsm8k_v1`, the Math Crew's pinned problems and reference answers (needs pandas and pyarrow) |
| `record_math_crew.py` | records real model answers for the Math Crew into `data/cassettes/math_crew_v1.json` (needs Ollama) |
| `build_index.py` | regenerates `docs/workspace-index.md` (one line per file) |
| `score_usability.py` | scores a usability-check results CSV (task success, SUS) against the thresholds in `docs/manuals/usability-check-protocol.md` and prints a Markdown summary |
| `apply_workspace_migration.py` | moves files that arrive at pre-reorganization paths (see `archive/README.md`); delete when no longer needed |

Add a row here for every new script.
