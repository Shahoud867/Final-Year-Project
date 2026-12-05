# docs/report: report sources (LaTeX)

The prescribed FAST-NUCES report template (`fast-nuces-bs.cls`, `main.tex`, `chapters/`, `references/`), filled with the FYP-1 Final report draft (the Mid draft is in the git history). The pristine copy as received is [`references/templates/fyp1-mid-report-template_latex.zip`](../../references/templates/fyp1-mid-report-template_latex.zip).

- **Status: FYP-1 Final draft (5 Dec 2026), 159 pages.** Revised with AI assistance (AI usage log, sessions 32 and 35) to cover the whole Iteration 2 list of the master plan, benchmark v2, the usability pilot and the measured NFRs. Each author must still rewrite their chapters in their own words (table below). Updated from the Mid draft with AI assistance (AI usage log, session 32): new chapter `chapter7_iteration2`, new appendices `appendix_form10`, `appendix_form13` and `appendix_user_manual`, and rewritten or updated front matter and Chapters 1, 3, 4, 8, 9, 10 and the conclusion. **Each author must rewrite their chapters in their own words before submission.** The exported PDF is `deliverables/stage-2-fyp1-final/FYP1-FinalReport-F26-060-Granite.pdf` (the panel's file name).
- **Build:** `pdflatex main`, `bibtex main`, `pdflatex main` twice (or upload the folder to Overleaf). Build output is git-ignored in this folder.
- **Template fixes** (rendering only, no style change): the class no longer prints the contents lists twice; `\projecttitle` and `\studentone` to `\studentthree` are defined in `main.tex`; `longtable` is loaded; the Students' Submission table starts on its own line. Packages the chapters need are added in one marked block in `main.tex`.
- **Figures** are in `figures/`: the diagrams of [`../diagrams/`](../diagrams/) converted from SVG to PDF (pdflatex cannot include SVG) and screenshots from [`../../evidence/`](../../evidence/). If a diagram changes, run `python scripts/build_report_figures.py` to convert them all again.

## Who writes what

Agreed split, about a third of the report each. Each author edits and commits only their own files, which doubles as per-member evidence.

| Author | Files in `chapters/` |
|---|---|
| Shahoud Shahid | `04_abstract`, `05_acknowledgments`, `06_executive_summary`, `07_abbreviations`, `chapter1_introduction`, `chapter3_iteration_plan`, `chapter10_fyp2_plan`, `conclusion`, `appendix_action_register`, `appendix_meetings` |
| Muhammad Noor Ul Haq | `chapter2_research`, `chapter4_requirements`, `chapter9_development_evidence`, `appendix_requirements`, `appendix_diagrams` |
| Saif Shahzad | `chapter5_design`, `chapter6_iteration1`, `chapter8_testing`, `appendix_test_cases`, `appendix_repository` |
| To assign (proposed) | `chapter7_iteration2` (Saif: verification, Investigate; Noor: evaluation sections), `appendix_form10` (Shahoud), `appendix_form13` (all), `appendix_user_manual` (Shahoud) |

File names follow the template; with `chapter7_iteration2` added, the rendered numbers match the file names (`chapter8_testing` is Chapter 8, `chapter10_fyp2_plan` Chapter 10, the conclusion Chapter 11). Appendices: A Form 10, B Form 13, C user manual, D proposal action register, E requirements, F test cases, G repository, H diagrams, I meetings.

- **Submitted PDFs** are exported to `deliverables/stage-N-*/` as `granite_report_<stage>_v<X.Y>.pdf` and never edited.
