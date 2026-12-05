# slides

Source of the FYP-1 Final slides. The exported files are in [`deliverables/stage-2-fyp1-final/`](../../deliverables/stage-2-fyp1-final/) and are never edited by hand.

| File | What it is |
|---|---|
| [`speaker-script.md`](speaker-script.md) | What to say, who says it, the clock and the click cues (generated; the same notes are in PowerPoint's Presenter View) |
| [`compliance-matrix.md`](compliance-matrix.md) | Each requirement of the evaluation and the slide that answers it |
| [`quality-report.md`](quality-report.md) | What was checked, how, and what was not |
| `svg/` | One self-playing animated SVG per slide (generated). Open in a browser or place in a web page; PowerPoint shows an SVG as a still picture |
| `assets/` | Real screenshots of the product (taken on 2 December 2026 from the local build in recorded mode), the two poster files, the logos and the Lucide icon paths (ISC licence) |
| [`scripts/slides/deck.py`](../../scripts/slides/deck.py) | **The slides themselves**: text, layout, notes and animation steps. Change content here |

## Which file to present

| File | Use |
|---|---|
| `granite_slides_fyp1-final_draft.pptx` | **Present this one.** Native shapes and PowerPoint animations, all editable (Animation Pane, Selection Pane). Needs PowerPoint 2016 or later on Windows |
| `granite_slides_fyp1-final_draft.html` | The same slides as animated SVG, in one offline file. Space or a clicker moves on, F is full screen, N shows notes and a timer. Use it if the room has no PowerPoint |
| `granite_slides_fyp1-final_draft.mp4` | Backup: the talk at the pace of the script, to speak over if both fail |
| `granite_slides_fyp1-final_draft.pdf` | Still version for submission or printing |

## Change and rebuild

Small changes (a word, a name, who speaks) can be made directly in PowerPoint. For anything that should reach all four files, edit `scripts/slides/deck.py`, then:

```powershell
python scripts/build_slides.py --video-deck $env:TEMP\granite-video-deck.pptx
powershell -ExecutionPolicy Bypass -File scripts/export_slides.ps1 -VideoDeck $env:TEMP\granite-video-deck.pptx
```

PowerPoint's video is about 40 MB; the committed one was compressed with `ffmpeg -an -c:v libx264 -crf 23 -pix_fmt yuv420p`.

Close the deck in PowerPoint first. The build needs Windows (it measures text with the Segoe UI fonts) and `python-pptx`, `lxml` and `Pillow`. It stops with a message if text leaves its box, leaves the slide or is smaller than 13.5 pt.

**Which poster?** The folder has two posters. Slide 4 shows `granite_poster_fyp1-final_draft`, which the stage README records as reported submitted. If the submitted one is `granite_poster_fyp1-final_v1.0.pdf`, rebuild with `--poster v1`.

## Where the numbers come from

| On the slides | Source |
|---|---|
| $662.00, $662.23, $452.03, $452.28, $661.98, 5 of 5, 0 of 2, the suspect scores | Run of order #W1023987 with the stale-price fault, recorded mode, on 2 December 2026 (`POST /api/runs`, then Investigate). Repeatable with the [demo runbook](../manuals/demo-runbook.md) |
| 9 of 30 and 0 of 30 (controls) | [Benchmark v0](../../research/eval/results/2026-11-15_benchmark-v0.md) |
| 100, 64, 44; 100, 90, 82; 100, 99, 96; the intervals; 30 of 30; 191 | [Benchmark v1](../../research/eval/results/2026-12-01_benchmark-v1.md) and its [notes](../../research/eval/results/2026-12-01_benchmark-v1-notes.md) |
| 40 of 40 (LangGraph); 11 of 12 Math Crew problems failed by the model on its own | [Benchmark v2](../../research/eval/results/2026-12-05_benchmark-v2-run2.md), the post-hoc repeat after the adapter fix, and its [notes](../../research/eval/results/2026-12-05_benchmark-v2-notes.md) |
| 668 tests | Run on 5 December 2026 on branch `feat/fyp1-planned-scope`: core 256, connectors 31, workflows 73, SDK 7, API 129, system 24, web 148 |
| SUS 72.5, 14 of 15 tasks | [Usability pilot](../../evidence/uat/2026-12-05_usability-check-summary.md), 5 December 2026 |
| 20 features, 8 + 12, and the FYP-2 items | [Feature catalogue](../manuals/feature-catalogue.md) (F1 to F20), the master plan and report Chapter 10 |
| Form 10 statuses | [Form 10](../registers/form-10-panel-actions.md), version 3.0 |
| Form 13 categories | [Form 13](../registers/form-13-genai-disclosure.md) |
| CI, CD and the live site | GitHub Actions on `main` (commit `96258e5`) and `/api/health`, both checked on 5 December 2026 |

## Design rules

Colours come from the poster: evergreen, teal and mint. Red means a wrong value, amber a suspect or something still open, green a verified result; nothing else is coloured. The five agents keep the same icons on every slide. Fonts are Segoe UI and Consolas because every Windows PC with Office has them.
