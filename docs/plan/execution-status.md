# Execution status

| | |
|---|---|
| Date | 2026-11-14 (sections 1 to 4 were written on 2026-10-07 and 2026-10-09; section 0 on 2026-10-11; the update below is the current state) |
| Companion to | [`master-plan.md`](master-plan.md) (the roadmap) and the Mid-1 rubric (`references/university/`) |
| Rule | A row says **Done** only if it can be shown today by a command or a file. Everything else says what is missing |
| Written by | The AI assistant that did the implementation (see [`ai-usage-log.md`](../registers/ai-usage-log.md)); not yet reviewed by the team |

## Current state, 2026-12-05 evening (session 35)

Branch `feat/fyp1-planned-scope` holds the whole Iteration 2 list (F14 to F20) in commit `7915a7d`, plus uncommitted revisions of the report, slides, demo video and audit fixes. It is **not pushed, not merged and not deployed**; the public demo serves `main`. The report now presents the original master plan as delivered, with the scope history condensed in Chapter 3 and kept in full in the change log.

| Area | Now | Evidence |
|---|---|---|
| Tests | Core 258, connectors 31, Refund Desk 61, Math Crew 9, SDK 7, Refund Desk on LangGraph 3, API 129, system 24, web 148 (670), all pass; browser test passes at both widths with parallel workers | Local runs, 5 Dec |
| Audit fixes | SQLite busy timeout (30 s); chunked bodies without a length refused (411); LangGraph package in the CI security scan; typing fixes | `apps/api/granite_api/db.py`, `main.py`, tests in `test_platform.py` |
| NFRs | NFR-01, -02 and -03 measured within target; a long-chain ranking limitation found | [`2026-12-05_nfr-measurements.md`](../../research/eval/results/2026-12-05_nfr-measurements.md) |
| Usability | Pilot with three outside users: 14 of 15 tasks unaided, mean SUS 72.5 | [`evidence/uat/`](../../evidence/uat/) |
| Open, needs people | Merge through a pull request; walkthroughs; review of the pre-registrations; signatures; tag `v0.2.0`; interviews and natural-failure labelling (moved to FYP-2) | |

## Update, 2026-12-05 (change C-09: the pre-C-05 FYP-1 plan, built after the Final)

On branch `feat/fyp1-planned-scope`, **not committed, not merged, not deployed, not approved** (C-09 is for the supervisor to decide).

| Area | Now | Evidence |
|---|---|---|
| Built | Redaction with a vault (F18, FR-SEC-01 now met in code), trace import and the Who&When converter (F10), check editor (F3), PDF report (F8), Math Crew (F11), fix suggestion (F15), recovered run (F16), SDK and LangGraph adapter with Refund Desk on LangGraph (F13) | [change log C-09](../registers/change-log.md), ADR-014 to ADR-016 |
| Tests | Core 256, connectors 31, SDK 7, Refund Desk 61, Math Crew 9, Refund Desk on LangGraph 3, API 127 (96%), system 23 (+1 skipped without a built UI), web 148: all pass; mypy strict and ruff clean; architecture rule covers the new packages | `pytest` in each package; `npx vitest run --no-file-parallelism` |
| Benchmark v2 | 128 runs, two workflows, two runtimes, pre-registered (prereg-v4). Run 1 found an adapter bug (E12 failed: 30/40); after the fix run 2 gave 40/40. No wrong confirmation. The 3B model got 11 of 12 Math Crew problems wrong on its own | [notes](../../research/eval/results/2026-12-05_benchmark-v2-notes.md) |
| Bug fixed on the way | A finding whose top suspect had no patch was closed to verification on opening, although the re-execution test could test it (affects the FYP-1 Final code too) | `apps/api/granite_api/services/analysis.py`; test in `test_imports.py` |
| Still open | Hosted database and migrations, reviewer login, Retail Agent, Who&When study (FYP-2); stakeholder interviews and a non-owner install (need people); the team's review and walkthroughs of all of the above | |

## Update, 2026-12-02 (FYP-1 Final)

| Area | Now | Evidence |
|---|---|---|
| Scope | C-05 and C-07 approved by the supervisor around 22 Nov (reported by the team; signed copies to attach); 14 of 21 capabilities built | [change log](../registers/change-log.md) |
| Re-execution test (C-08) | **Done** on branch `feat/fyp1-final-delivery`, not committed: a suspect no check can correct is tested by running it again against controls; rule VR-1/RX never refutes; never on imported runs | [ADR-013](../adr/adr-013-reexecution-test.md); core, API, system and web tests |
| Benchmark v1 | Pre-registered (`prereg-v3.md`, hashed before the code); run live 1 and 2 Dec. At 40% of step checks: top-1 96% with re-execution against 82% for the ranking and 44% for the earliest failing check; 0 wrong confirmations (191/191); origin re-run confirmed 27/30, innocent upstream 0/20. Judges: 3B 10/30, 7B 0/30 on the trace, 7B with the kept checks 12/30 against 24/30 for the ranking on the same cases. Ten of eleven predictions held; E11 held in part | [`research/eval/results/2026-12-01_benchmark-v1.md`](../../research/eval/results/2026-12-01_benchmark-v1.md) |
| Tests | Core 249 (93%), connectors 23 (92%), Refund Desk 61 (96%), API 94 (96%), system 24, web 142: all pass (593). Browser journey passes at desktop and phone width. Under full CPU load some web tests time out | `pytest` in each package; `npx vitest run`; `npx playwright test` |
| CI/CD and deployment | CI (five jobs incl. the browser test) and CD green on `main` (CI failed once, on `fad1d71`, and was fixed in PR #19); the Final build, tagged `v0.2.0` on `7c0bdd6`, is live at granite-demo.onrender.com with all twenty features; `main` is protected (four required checks); pull requests merged from all three accounts, so A6 is Done (5 Dec 2026) | GitHub Actions; [Form 10, A6](../registers/form-10-panel-actions.md) |
| Design pack | The 21 diagrams now show the scope approved in C-05: what Iteration 2 built is solid, what moved to FYP-2 is dashed, what was removed is gone; report figures converted from them | `scripts/build_design_pack.py --check`, `scripts/build_report_figures.py` |
| Report, slides, video | Final report drafted in `docs/report/` (builds); slide deck and backup video made; demo runbook v2.0; question bank | `deliverables/stage-2-fyp1-final/` |
| Open, needs people | Usability sessions with three outside people; code walkthroughs; tag `v0.2.0`; signatures on Forms 10 and 13 and on C-05/C-07; authors rewriting their report chapters | [final checklist](../../deliverables/stage-2-fyp1-final/README.md) |

## Update, 2026-11-25

| Area | Now | Evidence |
|---|---|---|
| Langfuse live verification | **Verified live** against Langfuse Cloud v4.86.0 (JP region): the connector was updated from the deprecated v1/v3 API to the current v4 API (OTLP ingestion, v2 observations, v3 scores). Full roundtrip: send a Refund Desk run via OTLP → read the trace back via v2 observations → map to Granite Trace v1 (5 steps, all fields match except timestamps truncated to ms by OTLP) → lineage from declared reads → checks fail identically → verdict score written on the origin step. All 8 live-check steps pass | [live check report](../../evidence/demos/2026-11-25_langfuse-live-check.json) |
| Connector API migration | `langfuse.py` updated: `POST /api/public/otel/v1/traces` (OTLP/HTTP JSON) replaces the removed `/api/public/ingestion`; `GET /api/public/v2/observations` (cursor pagination) replaces the removed `/api/public/traces` and `/api/public/observations`; `POST /api/public/scores` unchanged. `testing.py` updated with matching OTLP handler. All 20 connector tests pass | `pytest packages/granite_connectors` |

## Update, 2026-11-15

The five committed items of the [completion plan](fyp1-completion-plan.md) are implemented, tested and the evaluation was run, on branch `feat/fyp1-final-scope`, **uncommitted, unmerged, not deployed, and before the supervisor approved the scope (C-05)**. Checklist: completion plan, section 0.

| Area | Now | Evidence |
|---|---|---|
| Tests | 559 passing: core 221 (93% lines), connectors 20 (93%), Refund Desk 61, API 93 (96%), system 24, web 140; plus the Playwright browser journey (2: desktop and phone). The web suite passes in full when run file by file (`npx vitest run --no-file-parallelism`); with all files in parallel on a fully loaded machine some tests exceed their wait time | `pytest` in each package; `pytest tests/system`; `npm test`; `npm run e2e` |
| Interface (frontend roadmap P0 and P1) | Inbox with lifecycle tabs, Runs page, case file with a sticky verdict rail, run page tabs with checks under each step, flat design tokens, Granite mark, style guide. Browser journey with real-browser contrast checks passes locally; its CI job has not run on GitHub yet. No person has used the new screens | [roadmap section 10.1](../../apps/web/FRONTEND_DESIGN_ROADMAP.md), [Inbox](../../evidence/demos/2026-11-15_ui-inbox.png), [case file](../../evidence/demos/2026-11-15_ui-case-file-rail.png) |
| Integrations (C-07, extended scope) | Phoenix: send a run, import traces, investigate, write the verdict back. **Verified live** against a local Phoenix 21.0.0 server: the imported trace equals the original step by step, checks fail identically, replay confirms the origin, and the `granite.verdict` annotation shows on the Order Lookup span in Phoenix's own UI. Langfuse: **verified live** against Langfuse Cloud v4.86.0 on 2026-11-25 (see update above) | [Phoenix live check](../../evidence/demos/2026-11-15_phoenix-live-check.json), [Langfuse live check](../../evidence/demos/2026-11-25_langfuse-live-check.json), [Phoenix screenshot](../../evidence/demos/2026-11-15_phoenix-verdict-annotation.png), [Connections](../../evidence/demos/2026-11-15_connections-phoenix.png), [finding](../../evidence/demos/2026-11-15_imported-finding-verdict-sent.png); ADR-012 |
| Static checks | ruff, mypy strict (four packages), bandit, ESLint, tsc clean; architecture rule covers the new connectors layer; `npm audit --audit-level=high` clean (fixes the CI failure of 11 November) | as in CI |
| Generated artefacts | trace schema, design pack, system-test catalogue, traceability: all `--check` pass | `scripts/*.py --check` |
| Benchmark v0 (pre-registered, live, 40 runs) | Detection 30/30; clean runs flagged 1/10 (a genuine model error); top-1 at 40% check coverage: Granite 82% vs earliest-failing-check 44%; placebo confirmations: VR-1 0/30 vs one replay 9/30 | [results](../../research/eval/results/2026-11-15_benchmark-v0.md) and the [notes](../../research/eval/results/2026-11-15_benchmark-v0-notes.md), which list what the numbers do not support |
| Recorded mode | The cassette now also holds every answer of the benchmark, so all three faults, Investigate and Fault Lab batches on the 10 delivered tasks run with no model | `data/cassettes/refund_desk_v1.json` |

## Update, 2026-11-14

Checked on this date by the AI assistant; not yet reviewed by the team.

| Area | Now | Evidence |
|---|---|---|
| Product code | **Unchanged since 14 October.** The three commits since are documents | `git log --since=2026-10-15 --oneline` |
| CI on `main` | **Failing since 11 November.** The web job stops at the dependency audit: high-severity advisories in `undici` and `zod`, both with a fix available. The Python job passes. CD is skipped while CI fails | `gh run list --branch main`; `cd apps/web && npm audit --audit-level=high` |
| Tests, run locally today | Core 209, Refund Desk 49 and the API suite pass. Web and system suites not re-run today | `pytest` in each package |
| Since 11 October, now true | The code is on `main` through pull requests (eight merges, numbered #1 to #11); the service is deployed on Render; tag `v0.1.0-mid1` exists | [Deployment record](../registers/deployment-record.md); `git tag` |
| Still not true | No change is approved by the supervisor (C-01 to C-04 unsigned); no meeting minutes are on file; no GitHub issue exists; no member has done the code walkthrough; FR-SEC-01 is not met; the hosted database is lost on each deploy | [Change log](../registers/change-log.md); [`docs/meetings/`](../meetings/) |
| Final-1 features | Of the master plan's Final-1 Must list, F10 to F13, F15 to F18 and F20 are not started. One fault type | `workflows/refund_desk/refund_desk/faults.py` |
| Open pull request | #12 (draft) adds six poster versions with duplicated fonts to the stage-2 folder; its CI fails for the same audit reason | `gh pr view 12` |

What to do about it: [`fyp1-completion-plan.md`](fyp1-completion-plan.md), version 1.1.

## 0. Update, 2026-10-11

The requirement-by-requirement status for the mid evaluation is now the [compliance audit](../../deliverables/stage-1-fyp1-mid/granite_compliance-audit_fyp1-mid_v1.0.md); where it and section 4 below disagree, the audit is current. Changes since 2026-10-09, all **uncommitted** on this date:

| Area | Now | Evidence |
|---|---|---|
| Tests | **381 passing**: core 207 (97.5% lines), Refund Desk 49 (95.4%), API 71 (96.8%), system 22, web 32 | [Test results](../../evidence/reports/2026-10-11_test-results.md) |
| Design artefacts (rows 12 to 15, 20) | **Done:** 21 diagrams and a data dictionary generated from the code, one interactive file | [Design pack](../diagrams/design-pack.md) |
| Comments and naming (row 16) | **Done:** docstring and naming rules enforced by ruff; conventions on one page | [Coding standards](../manuals/coding-standards.md) |
| System-level tests (row 21) | **Done:** 22 black-box cases over real HTTP with a generated catalogue | [Catalogue](../manuals/system-test-cases.md) |
| CI/CD (row 19) | CI steps added (system tests, architecture check, test catalogue); CD workflow written. **Neither has run on GitHub** | [`ci.yml`](../../.github/workflows/ci.yml), [`cd.yml`](../../.github/workflows/cd.yml) |
| Panel actions, milestone log (rows 26, 27) | Rebuilt: Form 10 layout, re-checked statuses; work breakdown with recovery plan | [Form 10](../registers/form-10-panel-actions.md), [milestone log](../registers/milestone-log.md) |
| Walkthrough (row 28), repository evidence (row 30) | Study guide and an honest repository record written. **Still not done by the members** | [Walkthrough](../manuals/code-walkthrough.md), [repository evidence](../../evidence/repo/2026-10-11_repository-evidence.md) |
| Features and inputs | Feature catalogue and an in-app guide page | [Feature catalogue](../manuals/feature-catalogue.md) |
| Defects | D-21 to D-24 found and fixed, D-25 opened; FR-SEC-01 still not met (decision recorded in D-07) | [Defect list](../registers/defect-list.md) |

Unchanged and still true: nothing is deployed, `main` is not protected, there is no tag and no pull request, and no member has demonstrated understanding of the code.

## 1. Bottom line

A working vertical slice exists and runs on the author's machine: run a five-step multi-agent workflow on real retail data with a real local model, detect a silent failure with executable checks, rank where it began, prove it by replays with controls, record a human decision, and export a report. It is covered by automated tests and was driven end to end in a browser.

**Since 2026-10-09:** the code is on GitHub and CI passed there, including the container build and an end-to-end smoke test inside the container ([CI run 37924480165](../../evidence/repo/2026-10-09_ci-run-37924480165.md)).

**Not yet true, and the panel will ask about each:** nothing is deployed (a Render blueprint is ready, see the setup manual); `main` is not protected and there is no release tag; no member has demonstrated understanding of the code (the handbook's walkthrough); no report text exists; per-member pull-request evidence does not exist; the Mid-1 date is unknown.

## 2. Measured today (2026-10-07)

| Gate | Result | How to reproduce |
|---|---|---|
| Core library tests | 207 passed, 98% line coverage | `cd packages/granite_core && pytest --cov=granite_core` |
| Refund Desk tests | 49 passed, 95% | `cd workflows/refund_desk && pytest --cov=refund_desk` |
| API tests | 67 passed, 97% | `cd apps/api && pytest --cov=granite_api` |
| Web tests | 29 passed (includes automated accessibility checks) | `cd apps/web && npm test` |
| **Total** | **352 tests**, all passing, including failure cases (hostile expressions, provider down, illegal transitions, tampered evidence, rate limit, restart recovery) | |
| Lint | ruff clean on all Python; ESLint clean on the web app | `ruff check .`, `npm run lint` |
| Types | mypy strict clean (three packages); `tsc --noEmit` clean | `mypy granite_core` etc. |
| Security scan | bandit: no medium or high findings; `pip-audit` and `npm audit`: no known vulnerabilities | see the setup manual, section 6 |
| Generated files in step with code | trace JSON Schema, state machine, data flow and ER diagrams | `python scripts/export_trace_schema.py --check`, `python scripts/build_design_pack.py --check` |
| Workspace hygiene | 0 structure problems; 0 broken links | `python scripts/check_workspace.py`, `python scripts/check_links.py` |
| Smoke test on a live server | passed (run completes with one finding) | `bash scripts/smoke-test.sh <url>` |
| Clean install check | three packages installed non-editable in a fresh environment with container-style settings: UI served, run completed | repeated by hand; not automated |
| Real-model recording | 249 real answers of `llama3.2:3b` saved in `data/cassettes/refund_desk_v1.json` | `scripts/record_cassettes.py` |

Coverage and test counts include tests written by the same assistant that wrote the code; they show the code does what its author intended, not that the intent is right. The feasibility run below is the first check against something the code was not tuned on.

Functional requirements for Mid-1 (19 in the plan): see [requirements-trace.md](requirements-trace.md) for the status of each (done, partly met, not met) with implementation and tests. Two deviations from the plan's wording are recorded as change C-02g and C-02h in the [change log](../registers/change-log.md).

## 3. Feasibility validation (pre-registered)

Protocol: [`research/eval/prereg-v1.md`](../../research/eval/prereg-v1.md) (10 tasks, one fault, one small model, thresholds fixed before the run). Results and how to read them: [`research/eval/results/2026-10-07_refund-desk-feasibility-notes.md`](../../research/eval/results/2026-10-07_refund-desk-feasibility-notes.md).

| Metric | Result | Threshold |
|---|---|---|
| M1 detection | 10/10 | at least 90%: met |
| M2 false alarms on clean runs | 0 (one finding was a true natural failure) | 0: met |
| M3 top-1 attribution | 10/10 | at least 80%: met |
| M4 origin CONFIRMED | 9/10 (one miss: a second, masked fault) | at least 80%: met |
| M5 innocent step REFUTED | 10/10 | at least 80%: met |
| M6 runs completed | 20/20 | at least 95%: met |

Read the caveats before quoting: ten tasks, one fault, one small model; four tasks were not blind; the attribution test is easy by construction because the origin step has its own check; the plan's stricter criterion (95% over 20 runs) was not measured.

## 4. Mid-1 rubric rows (plan section 26 traceability, R-M1-xx)

| Rows | Requirement | Status | Evidence or gap |
|---|---|---|---|
| 09 | UI screens | Partly | Screens exist, checked in a browser at desktop and phone width, light and dark; automated accessibility audit passed ([record](../../evidence/reports/2026-10-07_accessibility-audit.md)); screenshots in [evidence/demos](../../evidence/demos/). No deployed slice, no manual accessibility or usability test |
| 12 | Structure design | Partly | [Architecture](../diagrams/architecture.md). No class or component diagram in a report |
| 13 | Behaviour design | Partly | [State machine](../diagrams/finding-state-machine.md), [data flow](../diagrams/refund-desk-dataflow.md), [sequence](../diagrams/verification-sequence.md). No activity diagram, DFD levels or data dictionary |
| 14 | Schema and ER | Partly | [ER diagram](../diagrams/database-schema.md) generated from the real tables. No migration history |
| 15 | Data structure and algorithm design | Partly | [ADR-004](../adr/adr-004-ast-check-dsl.md), [005](../adr/adr-005-provenance-first-attribution.md), [006](../adr/adr-006-vr1-verdict-rule.md). Not yet written up in report form |
| 16 | Comments and naming | Partly | Lint rules enforced (ruff E, F, I, B, C90, UP; mypy strict). The conventions are not extracted into one page |
| 17 | Static analysis | **Done** | ruff, mypy strict, bandit, pip-audit, ESLint, tsc, npm audit run on every push; [CI run 37924480165](../../evidence/repo/2026-10-09_ci-run-37924480165.md) |
| 18 | Unit tests (at least 30 including failures) | **Done** | 352 tests |
| 19 | CI/CD on GitHub | Partly | CI: **done**, four jobs green on GitHub including Docker build and smoke test ([CI run 37924480165](../../evidence/repo/2026-10-09_ci-run-37924480165.md)). CD: not yet; no hosted service, `main` not protected |
| 20 | Deployment diagram | Partly | In [architecture](../diagrams/architecture.md); two of three targets do not exist yet |
| 21 | System-level tests | Partly | Journey and error tests through the HTTP API ([`test_journeys.py`](../../apps/api/tests/test_journeys.py), [`test_platform.py`](../../apps/api/tests/test_platform.py)). No Playwright browser tests |
| 22 | Setup and tool manuals | Partly | [Setup](../manuals/setup-manual.md), [tool](../manuals/tool-manual.md) written. Not yet followed by a second person |
| 23, 24 | Working code and demo; core module with CI/CD on a live interface | Partly | Works locally; **no live URL, no tag** |
| 26 | Previous actions addressed (A1 to A6) | Drafted | [Panel action register](../registers/form-10-panel-actions.md), with the open gaps |
| 27 | Milestone log, recovery plan | Drafted | [Milestone log](../registers/milestone-log.md) |
| 28 | Code walkthrough by each member | **Not started** | Must be done by the members; this cannot be produced for them |
| 29 | A module validated beyond the happy path | **Done** | Clean run, REFUTED verdict, provider down, unrecorded task, illegal transitions: tests and the browser run |
| 30 | Repository evidence (tags, timeline, tasks, ownership) | **Not started** | Needs the members' own commits and pull requests |
| 32 | ADRs 001 to 010 | Drafted | [`docs/adr/`](../adr/). Owners and reviewers unassigned; "evidence of understanding" sections intentionally blank |
| 33 | Licences, data, ethics secured | Partly | [Licence register](../registers/dependency-licence-register.md) drafted; open items listed there. No consent template |
| 35 | Traceability matrix | Partly | [Functional requirements to code and tests](requirements-trace.md), generated and checked in CI (a missing Mid-1 requirement, a missing file or a missing test fails the check). Rubric rows are mapped by hand in this table; non-functional requirements are not traced yet |
| 36 | Dependency register | Drafted | [Register](../registers/dependency-licence-register.md) |
| 38 | Risk, security, privacy, limitations | Partly | [Defect list](../registers/defect-list.md) records open gaps. **FR-SEC-01 (redaction before storing) is not met** |
| 01 to 08, 25, 37, 39 to 43 | Report chapters, template, bibliography, meeting records | **Not started** | Must be written by the members in their own words in the prescribed LaTeX template. The documents above can serve as input, not as the text |
| 31 | Requirements baselined with stakeholders | **Not started** | No interviews recorded |
