# stage-2-fyp1-final

FYP-1 Final evaluation (panel presentation and demo, Form 4; report review, Form 5) and the poster evaluation.

## Files

| File | What it is | State |
|---|---|---|
| `FYP1-FinalReport-F26-060-Granite.pdf` | The Final report, built from [`docs/report/`](../../docs/report/). The file name is the one the panel prescribed, so it does not follow the workspace pattern | Draft, 159 pages, exported 5 December: each author must rewrite their chapters (AI-assisted draft, see Form 13) |
| `granite_poster_fyp1-final_draft.pdf`, `.jpg` | The poster (22.5 × 34.5 in, portrait); source [`docs/poster/`](../../docs/poster/), built by `scripts/build_poster.py` | Reported submitted |
| `granite_demo-video_fyp1-final_draft.mp4` | Backup demonstration video: the real interface and API in recorded mode, driven by `apps/web/e2e/demo.video.ts`, with captions in a strip below the interface, so they cover nothing on screen (3 min 7 s): the core case, a model fix suggestion refuted by replay, the PDF report, the recovered run, Math Crew, the check editor and file import | Re-recorded 2026-12-05 from `main` at `984ae91`, after the captions were moved off the page headers; the fix suggestion was recorded once from the local model and added to the Refund Desk cassette |
| `granite_design-pack_fyp1-final_draft.html` | The 21 design diagrams, generated from the code | Current |
| `granite_poster_fyp1-final_v1.0.pdf` | Poster version added by Noor in PR #13 (25 November) | To confirm: which of the two posters was submitted |
| `granite_slides_fyp1-final_draft.pptx` | **The presentation**: 12 slides, 6:30, native PowerPoint shapes and animations, speaker notes. Present this file | Rebuilt 2026-12-05; rehearsal open |
| `granite_slides_fyp1-final_draft.html`, `.mp4`, `.pdf` | The same slides as animated SVG in one offline file, as a backup video at the pace of the script, and as a still PDF | Built from the same source |
| `granite_progress-summary_fyp1-final_draft.pdf` | One-page plain-language summary (22 Nov) | Superseded by the report |

The slides replace the first version (a claude.ai Slides artifact). Source, speaker script, compliance matrix and quality report: [`docs/slides/`](../../docs/slides/README.md).

## Final checklist (5 December 2026)

Done and shown by a file or a command:

- [x] Every FYP-1 feature of the master plan built and tested (F1 to F20, [feature catalogue](../../docs/manuals/feature-catalogue.md)); F14 to F20 on branch `feat/fyp1-planned-scope`
- [x] Three pre-registered benchmarks (v0, v1, v2) with baselines, including the failed first run of v2 ([results](../../research/eval/results/))
- [x] Usability pilot with three people outside the team: 14 of 15 tasks unaided, mean SUS 72.5 ([summary](../../evidence/uat/2026-12-05_usability-check-summary.md))
- [x] Report with Forms 10 and 13 as Appendices A and B, a user manual (Appendix C) and the FYP-2 plan (Chapter 10)
- [x] Slides and backup videos rebuilt for the final implementation
- [x] CI and CD green on `main`; `main` deployed to <https://granite-demo.onrender.com>

Needs people, in this order:

- [ ] **Merge** the branch `feat/fyp1-planned-scope` through a pull request, so F14 to F20, benchmark v2 and the revised report reach `main`, CI and the hosted demo
- [ ] Each author **rewrites their report chapters** in their own words (split in [`docs/report/README.md`](../../docs/report/README.md)), then rebuild the PDF
- [ ] **Confirm** the owner of record for each Iteration 2 feature (report Table 3.2) and that the pilot participants agreed to be named
- [ ] **Review** the re-execution test and the three pre-registrations; they were drafted by the AI assistant, and Form 13 says your review is open
- [ ] **Code walkthrough**: each member explains their module to the other two ([walkthrough](../../docs/manuals/code-walkthrough.md))
- [ ] **Sign** Form 13 and the anti-plagiarism and authors' declarations
- [ ] **Tag** `v0.2.0` on the commit you demonstrate
- [ ] **Rehearse** the talk twice with a clock and the [speaker script](../../docs/slides/speaker-script.md)
- [ ] Run the report through the university's similarity checker before submission
