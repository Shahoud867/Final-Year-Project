# Compliance matrix: FYP-1 Final slides

Date: 5 December 2026. Slide numbers refer to `granite_slides_fyp1-final_draft.pptx`.

Sources: **H** = [BS FYP handbook 2026](../../references/university/bs-fyp-handbook-2026.pdf) (Form 4 p. 39, Form 5 p. 40, Form 10 p. 45, Form 13 p. 46, poster p. 17). **I** = the panel's presentation instructions as given by the team in the request for this deck; no written copy is in the repository, so compare this column with the original message.

## Presentation instructions

| # | Requirement | Source | Where | State |
|---|---|---|---|---|
| 1 | Presentation of 5 to 7 minutes | I | Whole deck: 12 slides, 6:30 at about 130 words a minute ([script](speaker-script.md)) | Met on paper; **rehearse with a clock** |
| 2 | Uninterrupted | I | No video, link or app switch before slide 12 | Met |
| 3 | Live demonstration follows | I, H Form 4 | Slide 12 hands over; steps in the [demo runbook](../manuals/demo-runbook.md) | Met |
| 4 | Poster covered | I, H Form 4 (10) | Slide 4: the full poster, two panels enlarged, what changed since | Met; **confirm which poster was submitted** |
| 5 | Mid-evaluation feedback and actions | I, H Form 4 (10) | Slide 7: A7 (Mid-1) and the six earlier actions | Met |
| 6 | Iteration plan | I | Slide 8: four iterations, dates, the 20 built features and the FYP-2 items | Met |
| 7 | Current iteration and completed work | I, H Form 4 (25) | Slide 9 (real screens, tests, live state), slide 10 (results) | Met |
| 8 | Form 10 | I, H p. 45 | Slide 7: action ID, comment, action taken, status, what is open. Owner, due date and evidence links are in report Appendix A: the handbook says the panel "checks status and evidence link, not long explanations" | Met |
| 9 | Form 13 | I, H p. 46 | Slide 11: tool, where used, category, students' part, how it was checked, what is open. Full sheet in report Appendix B | Met; **signatures open** |

## Form 4 criteria

| Criterion | Marks | Slides | Evidence shown |
|---|---|---|---|
| Poster | 10 | 4 | The poster and its current state |
| Previous mid/proposal actions addressed | 10 | 7 | Seven actions: six done, one partly, with the gap named; usability pilot (SUS 72.5) |
| Implementation progress against approved scope | 25 | 8, 9 | All 20 FYP-1 features of the master plan built and tested, two research tasks behind (interviews, labelling); screens of the working product |
| Quality and robustness of live demo | 15 | 12, then the demo | Demo steps; edge cases are Part B of the runbook |
| Testing on completed modules | 10 | 9, 10 | 668 tests, CI and CD; three benchmarks against baselines with intervals; edge cases in the notes of slide 9 |
| Design evolution and updated artefacts | 10 | 5, 6, 7 | Architecture as built, with file import, redaction and the LangGraph runtime; re-run test and fix suggestions added in this iteration; before and after of the interface |
| Code quality, modularity and integration readiness | 10 | 5 | Core without web, network or database code, enforced in CI; connectors as a separate part |
| Responsible tool / API / GenAI ownership | 5 | 11 | Category, boundary and checks |
| Presentation and Q&A, team coordination | 5 | All | Three speakers (Shahoud 2:30, Saif 2:05, Noor 1:55); "If asked" notes under the slides; [question bank](../manuals/defense-qa-fyp1-final.md) |

## Requirements on the report, not on the slides

| Requirement | State seen on 5 December 2026 |
|---|---|
| Mid Report structure kept, version 2.0 | Checked by the report work, not by this one: [report README](../report/README.md) |
| Form 5 criteria | Report Chapters 4 to 10; the slides repeat only results and limits |
| Forms 10 and 13 in the appendices | Appendices A and B exist (`appendix_form10.tex`, `appendix_form13.tex`); Form 13 is not signed |

## Gaps the slides show openly

Pull requests from every member and tag v0.2.0; the deployment of the newest seven features (merged into `main`, not yet deployed because CI on `main` failed); code walkthroughs, review and signatures for Form 13; faults and workflows written by the team; one small model that failed 11 of 12 Math Crew problems on its own. Slides 7 and 9 change with two switches at the top of `scripts/slides/deck.py`: set `A6_DONE` or `NEWEST_LIVE` to `True` only after checking the fact on GitHub or the live site, then rebuild. If a Form 13 gap is closed, change slide 11 and its notes.
