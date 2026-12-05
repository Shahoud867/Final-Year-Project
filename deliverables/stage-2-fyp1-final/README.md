# stage-2-fyp1-final

FYP-1 Final evaluation (panel presentation and demo, Form 4; report review, Form 5) and the poster evaluation.

## Files

| File | What it is | State |
|---|---|---|
| `FYP1-FinalReport-F26-060-Granite.pdf` | The Final report, built from [`docs/report/`](../../docs/report/). The file name is the one the panel prescribed, so it does not follow the workspace pattern | Draft, 142 pages, exported 2 December: each author must rewrite their chapters (AI-assisted draft, disclosed in Form 13) and the team must sign the declarations |
| `granite_poster_fyp1-final_draft.pdf`, `.jpg` | The poster (22.5 × 34.5 in, portrait); source [`docs/poster/`](../../docs/poster/), built by `scripts/build_poster.py` | Reported submitted |
| `granite_demo-video_fyp1-final_draft.mp4` | Backup demonstration video: the real interface and API in recorded mode, driven by `apps/web/e2e/demo.video.ts`, with captions (1 min 58 s) | Recorded 2026-12-02 |
| `granite_design-pack_fyp1-final_draft.html` | The 21 design diagrams, generated from the code | Current |
| `granite_poster_fyp1-final_v1.0.pdf` | Poster version added by Noor in PR #13 (25 November) | To confirm: which of the two posters was submitted |
| `granite_slides_fyp1-final_draft.pptx` | **The presentation**: 12 slides, 6:30, native PowerPoint shapes and animations, speaker notes. Present this file | Built 2026-12-02; rehearsal open |
| `granite_slides_fyp1-final_draft.html`, `.mp4`, `.pdf` | The same slides as animated SVG in one offline file, as a backup video at the pace of the script, and as a still PDF | Built from the same source |
| `granite_progress-summary_fyp1-final_draft.pdf` | One-page plain-language summary (22 Nov) | Superseded by the report |

The slides replace the first version (a claude.ai Slides artifact). Source, speaker script, compliance matrix and quality report: [`docs/slides/`](../../docs/slides/README.md).

## Final checklist (2 December 2026)

Done and shown by a file or a command:

- [x] Five C-05 items, Phoenix and Langfuse (C-07) and the re-execution test (C-08) merged or on branch `feat/fyp1-final-delivery`, all tests passing ([execution status](../../docs/plan/execution-status.md))
- [x] Two pre-registered benchmarks on the same 40 runs, with baselines and ablations; ten of eleven predictions held, one in part ([results](../../research/eval/results/))
- [x] Report with Forms 10 and 13 as appendices (Appendices A and B), a user manual (Appendix C) and the FYP-2 evaluation plan (Chapter 10)
- [x] Slides (visual redesign of 2 December) covering poster, feedback, actions, iteration plan, current iteration, Forms 10 and 13, and the demo
- [x] Demo runbook v2.0 ([`docs/manuals/demo-runbook.md`](../../docs/manuals/demo-runbook.md)) and backup video
- [x] Question bank ([`docs/manuals/defense-qa-fyp1-final.md`](../../docs/manuals/defense-qa-fyp1-final.md))
- [x] CI and CD green on `main`; Final build deployed to <https://granite-demo.onrender.com>

Needs people, in this order:

- [ ] **Commit and push** the branch `feat/fyp1-final-delivery` through a pull request, so the re-execution test, benchmark v1 and the report reach `main` and the hosted demo
- [ ] Each author **rewrites their report chapters** in their own words (split in [`docs/report/README.md`](../../docs/report/README.md)), then rebuild the PDF
- [ ] **Confirm the facts only you know**: that Mid-1 raised no comments beyond the supervisor's comments on the draft report, and what each member did in Iteration 2 (the report describes commit accounts, not who did the work)
- [ ] **Review** the re-execution test ([ADR-013](../../docs/adr/adr-013-reexecution-test.md)) and both pre-registrations; they were drafted by the AI assistant, and Form 13 says your review is open
- [ ] **Code walkthrough**: each member explains their module to the other two ([walkthrough](../../docs/manuals/code-walkthrough.md), section 6)
- [ ] **Usability check** with three people outside the team ([protocol](../../docs/manuals/usability-check-protocol.md)); record in `evidence/uat/`
- [ ] **Sign** Form 13 and the anti-plagiarism and authors' declarations; attach the supervisor's signed approval of C-05 and C-07
- [ ] **Tag** `v0.2.0` on the commit you demonstrate
- [ ] **Rehearse** the 5 to 7 minute talk twice with a clock and the [speaker script](../../docs/slides/speaker-script.md), on the laptop and projector you will use
- [ ] Run the report through the university's similarity checker before submission
