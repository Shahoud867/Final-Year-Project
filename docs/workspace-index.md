# Workspace index (generated)

Generated 2026-12-05 by `python scripts/build_index.py`. **Do not edit by hand.** One line per file (path and title); `data/raw/` is summarised per dataset. Layout and naming rules: [`workspace-guide.md`](workspace-guide.md). Old paths: [`archive/migration-map_2026-10-06.tsv`](../archive/migration-map_2026-10-06.tsv).

Entries: 1177

## (repository root)

| Path | Title / description |
|---|---|
| `.dockerignore` |  |
| `.env.example` |  |
| `.gitattributes` |  |
| `.gitignore` |  |
| `CLAUDE.md` | Orientation for AI sessions |
| `docker-compose.yml` |  |
| `Dockerfile` |  |
| `README.md` | Granite (F26-060) |
| `render.yaml` |  |

## docs  (active)

| Path | Title / description |
|---|---|
| `docs/adr/adr-000-template.md` | ADR-000: <short decision title> |
| `docs/adr/adr-001-modular-monolith.md` | ADR-001: One repository, a framework-free core library and thin application layers |
| `docs/adr/adr-002-own-runner-first.md` | ADR-002: Build a small workflow runner before adopting an agent framework |
| `docs/adr/adr-003-persistence-sqlalchemy.md` | ADR-003: SQLAlchemy with SQLite by default and PostgreSQL by connection string |
| `docs/adr/adr-004-ast-check-dsl.md` | ADR-004: Checks are written in a small expression language evaluated over a restricted syntax tree |
| `docs/adr/adr-005-provenance-first-attribution.md` | ADR-005: Rank where a failure began from recorded data flow first, structure second |
| `docs/adr/adr-006-vr1-verdict-rule.md` | ADR-006: Decide verification verdicts with a fixed, published rule (VR-1) |
| `docs/adr/adr-007-free-hosting-render.md` | ADR-007: Host the public demo on a free web-service tier |
| `docs/adr/adr-008-llm-provider-and-recorded-mode.md` | ADR-008: Language models sit behind one interface, and every answer can be recorded and replayed |
| `docs/adr/adr-009-trace-schema-v1.md` | ADR-009: One versioned trace format for every run, replay and import |
| `docs/adr/adr-010-git-branching.md` | ADR-010: Work on short-lived branches, review every change, release from main |
| `docs/adr/adr-011-check-derived-interventions.md` | ADR-011: Take the corrected value for a replay from the failed check, not from a hand-written repair rule |
| `docs/adr/adr-012-observability-connectors.md` | ADR-012: Connect to Phoenix and Langfuse through a separate, dependency-free connectors package |
| `docs/adr/adr-013-reexecution-test.md` | ADR-013: Test a suspect with no corrected value by running it again (re-execution test, rule VR-1/RX) |
| `docs/adr/adr-014-redaction-vault.md` | ADR-014: Store personal data as tokens, keep the originals in a separate vault |
| `docs/adr/adr-015-versioned-checks.md` | ADR-015: Checks are edited as append-only versions; the newest version applies to new work |
| `docs/adr/adr-016-langgraph-adapter.md` | ADR-016: Run LangGraph nodes under Granite's runner for replay; use LangGraph's own checkpoints only as a cross-check |
| `docs/adr/README.md` | docs/adr: architecture decision records |
| `docs/brand/granite-favicon-concept.svg` |  |
| `docs/brand/granite-logo-brief.md` | Granite logo: analysis, concepts and master design prompt |
| `docs/brand/granite-mark-concept-mono.svg` |  |
| `docs/brand/granite-mark-concept.svg` |  |
| `docs/brand/README.md` | brand |
| `docs/diagrams/activity-investigation.svg` |  |
| `docs/diagrams/algorithm-design.md` | Data structure and algorithm design |
| `docs/diagrams/architecture.md` | Architecture and structure design |
| `docs/diagrams/attribution-algorithm.svg` |  |
| `docs/diagrams/behaviour.md` | Behaviour design |
| `docs/diagrams/call-graph.svg` |  |
| `docs/diagrams/check-pipeline.svg` |  |
| `docs/diagrams/component-diagram.svg` |  |
| `docs/diagrams/data-dictionary.md` | Data dictionary |
| `docs/diagrams/database-schema.md` | Database schema |
| `docs/diagrams/database-schema.svg` |  |
| `docs/diagrams/deployment-diagram.svg` |  |
| `docs/diagrams/design-pack.md` | Design pack (Iterations 1 and 2) |
| `docs/diagrams/dfd-context.svg` |  |
| `docs/diagrams/dfd-level-1.svg` |  |
| `docs/diagrams/domain-model.svg` |  |
| `docs/diagrams/finding-state-machine.md` | Finding state machine |
| `docs/diagrams/finding-state-machine.svg` |  |
| `docs/diagrams/interaction-overview.svg` |  |
| `docs/diagrams/investigation-flow.svg` |  |
| `docs/diagrams/layer-diagram.svg` |  |
| `docs/diagrams/README.md` | docs/diagrams |
| `docs/diagrams/refund-desk-dataflow.md` | Refund Desk data lineage |
| `docs/diagrams/refund-desk-dataflow.svg` |  |
| `docs/diagrams/replay-plan.svg` |  |
| `docs/diagrams/run-sequence.svg` |  |
| `docs/diagrams/structure-chart.svg` |  |
| `docs/diagrams/use-case-diagram.svg` |  |
| `docs/diagrams/verification-sequence.md` | Sequence diagrams |
| `docs/diagrams/verification-sequence.svg` |  |
| `docs/diagrams/vr1-decision.svg` |  |
| `docs/manuals/code-walkthrough.md` | Code walkthrough |
| `docs/manuals/coding-standards.md` | Coding standards |
| `docs/manuals/defense-qa-fyp1-final.md` | Defense questions and answers: FYP-1 Final |
| `docs/manuals/demo-runbook.md` | Demo runbook: FYP-1 Final |
| `docs/manuals/feature-catalogue.md` | Feature catalogue |
| `docs/manuals/README.md` | docs/manuals |
| `docs/manuals/setup-manual.md` | Setup manual |
| `docs/manuals/system-test-cases.md` | System test cases |
| `docs/manuals/tool-manual.md` | Tool manual: using Granite |
| `docs/manuals/usability-check-protocol.md` | Usability check protocol (panel action A1) |
| `docs/manuals/usability-results-template.csv` |  |
| `docs/meetings/README.md` | docs/meetings |
| `docs/plan/execution-status.md` | Execution status |
| `docs/plan/fyp1-completion-plan.md` | FYP-1 completion plan |
| `docs/plan/fyp1-final-summary.html` | Granite FYP-1 Final summary |
| `docs/plan/integrations-strategy.md` | Integrations strategy: Granite on Langfuse and Arize Phoenix |
| `docs/plan/master-plan.md` | Granite — FYP Master Execution Plan |
| `docs/plan/product-strategy.md` | Granite product strategy and roadmap |
| `docs/plan/README.md` | plan |
| `docs/plan/requirements-trace.json` |  |
| `docs/plan/requirements-trace.md` | Requirements traceability (functional requirements, FYP-1) |
| `docs/poster/assets/fast-logo.png` |  |
| `docs/poster/assets/granite-logo.png` |  |
| `docs/poster/assets/icons/docker.svg` |  |
| `docs/poster/assets/icons/fastapi.svg` |  |
| `docs/poster/assets/icons/ollama.svg` |  |
| `docs/poster/assets/icons/python.svg` |  |
| `docs/poster/assets/icons/react.svg` |  |
| `docs/poster/assets/icons/sqlite.svg` |  |
| `docs/poster/assets/icons/typescript.svg` |  |
| `docs/poster/assets/screen-overview.png` |  |
| `docs/poster/assets/screen-trace.png` |  |
| `docs/poster/assets/screen-verify.png` |  |
| `docs/poster/granite-poster.html` | Granite FYP-1 Poster |
| `docs/registers/ai-usage-log.md` | AI Usage Log — Granite |
| `docs/registers/change-log.md` | Change log |
| `docs/registers/defect-list.md` | Defect list |
| `docs/registers/dependency-licence-register.md` | Dependency and licence register |
| `docs/registers/deployment-record.md` | ﻿# Deployment record |
| `docs/registers/form-10-panel-actions.md` | Panel action register (handbook Form 10) |
| `docs/registers/form-13-genai-disclosure.md` | Form 13 — External Tool / API / GenAI Disclosure Sheet |
| `docs/registers/milestone-log.md` | Milestone log and iteration plan |
| `docs/registers/README.md` | docs/registers |
| `docs/registers/risk-register.md` | Granite — RAID Register (Risks, Assumptions, Issues, Dependencies) |
| `docs/report/.gitignore` |  |
| `docs/report/chapters/01_students_submission.tex` |  |
| `docs/report/chapters/02_anti_plagiarism.tex` |  |
| `docs/report/chapters/03_authors_declaration.tex` |  |
| `docs/report/chapters/04_abstract.tex` |  |
| `docs/report/chapters/05_acknowledgments.tex` |  |
| `docs/report/chapters/06_executive_summary.tex` |  |
| `docs/report/chapters/07_abbreviations.tex` |  |
| `docs/report/chapters/appendix_action_register.tex` |  |
| `docs/report/chapters/appendix_diagrams.tex` |  |
| `docs/report/chapters/appendix_form10.tex` |  |
| `docs/report/chapters/appendix_form13.tex` |  |
| `docs/report/chapters/appendix_meetings.tex` |  |
| `docs/report/chapters/appendix_repository.tex` |  |
| `docs/report/chapters/appendix_requirements.tex` |  |
| `docs/report/chapters/appendix_test_cases.tex` |  |
| `docs/report/chapters/appendix_user_manual.tex` |  |
| `docs/report/chapters/chapter10_fyp2_plan.tex` |  |
| `docs/report/chapters/chapter1_introduction.tex` |  |
| `docs/report/chapters/chapter2_research.tex` |  |
| `docs/report/chapters/chapter3_iteration_plan.tex` |  |
| `docs/report/chapters/chapter4_requirements.tex` |  |
| `docs/report/chapters/chapter5_design.tex` |  |
| `docs/report/chapters/chapter6_iteration1.tex` |  |
| `docs/report/chapters/chapter7_iteration2.tex` |  |
| `docs/report/chapters/chapter8_testing.tex` |  |
| `docs/report/chapters/chapter9_development_evidence.tex` |  |
| `docs/report/chapters/conclusion.tex` |  |
| `docs/report/fast-nuces-bs.cls` |  |
| `docs/report/figures/2026-10-07_new-run-form-running.jpg` |  |
| `docs/report/figures/2026-10-11_finding-confirmed-reviewed-evidence.png` |  |
| `docs/report/figures/2026-10-11_guide-features-inputs-outputs.png` |  |
| `docs/report/figures/2026-10-11_investigations-list-filters.png` |  |
| `docs/report/figures/2026-10-11_render-service-live.png` |  |
| `docs/report/figures/2026-10-11_render-smoke-test.png` |  |
| `docs/report/figures/2026-10-11_run-detail-checks-graph.png` |  |
| `docs/report/figures/2026-10-11_run-errored-unrecorded-task.png` |  |
| `docs/report/figures/2026-10-13_ui-before-after.png` |  |
| `docs/report/figures/activity-investigation.pdf` |  |
| `docs/report/figures/attribution-algorithm.pdf` |  |
| `docs/report/figures/call-graph.pdf` |  |
| `docs/report/figures/check-pipeline.pdf` |  |
| `docs/report/figures/component-diagram.pdf` |  |
| `docs/report/figures/database-schema.pdf` |  |
| `docs/report/figures/deployment-diagram.pdf` |  |
| `docs/report/figures/dfd-context.pdf` |  |
| `docs/report/figures/dfd-level-1.pdf` |  |
| `docs/report/figures/domain-model.pdf` |  |
| `docs/report/figures/finding-state-machine.pdf` |  |
| `docs/report/figures/interaction-overview.pdf` |  |
| `docs/report/figures/investigation-flow.pdf` |  |
| `docs/report/figures/layer-diagram.pdf` |  |
| `docs/report/figures/refund-desk-dataflow.pdf` |  |
| `docs/report/figures/replay-plan.pdf` |  |
| `docs/report/figures/run-sequence.pdf` |  |
| `docs/report/figures/structure-chart.pdf` |  |
| `docs/report/figures/use-case-diagram.pdf` |  |
| `docs/report/figures/verification-sequence.pdf` |  |
| `docs/report/figures/vr1-decision.pdf` |  |
| `docs/report/main.aux` |  |
| `docs/report/main.bbl` |  |
| `docs/report/main.blg` |  |
| `docs/report/main.fdb_latexmk` |  |
| `docs/report/main.fls` |  |
| `docs/report/main.lof` |  |
| `docs/report/main.log` |  |
| `docs/report/main.lot` |  |
| `docs/report/main.out` |  |
| `docs/report/main.pdf` |  |
| `docs/report/main.tex` |  |
| `docs/report/main.toc` |  |
| `docs/report/README.md` | docs/report: report sources (LaTeX) |
| `docs/report/references/references.bib` |  |
| `docs/report/ThesisFigs/FASTLogo.jpg` |  |
| `docs/report/tikz-uml.sty` |  |
| `docs/slides/assets/fast-logo.png` |  |
| `docs/slides/assets/granite-emblem.png` |  |
| `docs/slides/assets/icons-lucide.json` |  |
| `docs/slides/assets/poster-draft.jpg` |  |
| `docs/slides/assets/poster-v1.jpg` |  |
| `docs/slides/assets/screen-before.png` |  |
| `docs/slides/assets/screen-case.png` |  |
| `docs/slides/assets/screen-fault-lab.png` |  |
| `docs/slides/assets/screen-verdict.png` |  |
| `docs/slides/compliance-matrix.md` | Compliance matrix: FYP-1 Final slides |
| `docs/slides/quality-report.md` | Quality report: FYP-1 Final slides |
| `docs/slides/README.md` | slides |
| `docs/slides/speaker-script.md` | Speaker script: FYP-1 Final slides |
| `docs/slides/svg/01-cover.svg` |  |
| `docs/slides/svg/02-problem.svg` |  |
| `docs/slides/svg/03-solution.svg` |  |
| `docs/slides/svg/04-poster.svg` |  |
| `docs/slides/svg/05-architecture.svg` |  |
| `docs/slides/svg/06-proof.svg` |  |
| `docs/slides/svg/07-feedback.svg` |  |
| `docs/slides/svg/08-plan.svg` |  |
| `docs/slides/svg/09-completed.svg` |  |
| `docs/slides/svg/10-results.svg` |  |
| `docs/slides/svg/11-disclosure.svg` |  |
| `docs/slides/svg/12-demo.svg` |  |
| `docs/workspace-guide.md` | Granite Workspace Guide |

## research  (active)

| Path | Title / description |
|---|---|
| `research/eval/benchmark_v0.py` | Benchmark v0 on Refund Desk: three fault types, four baselines, a coverage ablation and a nondeterminism ablat |
| `research/eval/benchmark_v1.py` | Benchmark v1 on Refund Desk: the re-execution test (ADR-013), verification as a trust label, a 7B judge. |
| `research/eval/benchmark_v2.py` | Benchmark v2 (pre-registration v4): two workflows, two runtimes, 128 runs, recorded answers only. |
| `research/eval/measure_fcp.mjs` |  |
| `research/eval/measure_nfr.py` | Measure the performance requirements NFR-01 and NFR-02 (master plan section 31, week 13) on this machine. |
| `research/eval/prereg-v1.md` | Pre-registration v1: Refund Desk feasibility validation |
| `research/eval/prereg-v2.md` | Pre-registration v2: benchmark v0 on Refund Desk (three fault types, baselines, two ablations) |
| `research/eval/prereg-v3.md` | Pre-registration v3: benchmark v1 on Refund Desk (re-execution test, verification as a trust label, a stronger judge) |
| `research/eval/prereg-v4.md` | Pre-registration v4: benchmark v2 (two workflows, two runtimes, at least 120 runs) |
| `research/eval/README.md` | research/eval |
| `research/eval/results/2026-10-07_refund-desk-feasibility-notes.md` | Refund Desk feasibility validation: results and how to read them |
| `research/eval/results/2026-10-07_refund-desk-feasibility.json` |  |
| `research/eval/results/2026-10-07_refund-desk-feasibility.md` | Refund Desk feasibility validation, 2026-10-07 |
| `research/eval/results/2026-11-15_benchmark-v0-notes.md` | Benchmark v0, 2026-11-15: how to read the results |
| `research/eval/results/2026-11-15_benchmark-v0.json` |  |
| `research/eval/results/2026-11-15_benchmark-v0.md` | Benchmark v0, Refund Desk (2026-11-15) |
| `research/eval/results/2026-12-01_benchmark-v1-notes.md` | Benchmark v1, 2026-12-01: how to read the results |
| `research/eval/results/2026-12-01_benchmark-v1.json` |  |
| `research/eval/results/2026-12-01_benchmark-v1.md` | Benchmark v1, Refund Desk (2026-12-01) |
| `research/eval/results/2026-12-05_benchmark-v2-notes.md` | Benchmark v2, 2026-12-05: how to read the results |
| `research/eval/results/2026-12-05_benchmark-v2-run1.json` |  |
| `research/eval/results/2026-12-05_benchmark-v2-run1.md` | Benchmark v2 (2026-12-05) |
| `research/eval/results/2026-12-05_benchmark-v2-run2.json` |  |
| `research/eval/results/2026-12-05_benchmark-v2-run2.md` | Benchmark v2 (2026-12-05) |
| `research/eval/results/2026-12-05_benchmark-v2-run3.json` |  |
| `research/eval/results/2026-12-05_benchmark-v2-run3.md` | Benchmark v2 (2026-12-05) |
| `research/eval/results/2026-12-05_nfr-measurements-run2.json` |  |
| `research/eval/results/2026-12-05_nfr-measurements-run2.md` | Performance measurements (2026-12-05) |
| `research/eval/results/2026-12-05_nfr-measurements.json` |  |
| `research/eval/results/2026-12-05_nfr-measurements.md` | Performance measurements (2026-12-05) |
| `research/eval/results/run.log` |  |
| `research/eval/summarize_v1.py` | Recompute benchmark v1's metrics and Markdown summary from the stored per-run rows (no model call, no re-run). |
| `research/eval/validate_refund_desk.py` | Mid-1 feasibility validation of Granite on Refund Desk. Protocol: research/eval/prereg-v1.md (read it first). |
| `research/literature/errorprobe-baseline-selection.md` | Why ErrorProbe Is the Selected SOTA Baseline |
| `research/literature/literature-landscape-analysis.md` | Multi-Agent Failure Attribution — Full Literature Landscape |
| `research/literature/literature-review-sheet.xlsx` |  |
| `research/literature/paper-release-timeline.md` | Multi-Agent Failure Attribution — Release Timeline (Most Recent → Oldest) |
| `research/market/agentic-ai-market-survey-integration.md` | Agentic AI Market Survey — Full Content, and Integration Audit |
| `research/market/commercial-product-comparison.md` | Commercial Product & Prior-FYP Comparison — Granite vs. the Existing Market and Department Archive |
| `research/README.md` | research |
| `research/spikes/poc-spike-outputs-full.md` | Granite — Full POC Spike Outputs, With Reasoning |
| `research/spikes/poc_spike1_errorprobe_repro.py` | POC Spike 1 -- reproduce ErrorProbe's methodology (simplified) against a small |
| `research/spikes/poc_spike1_errorprobe_repro_output.json` |  |
| `research/spikes/poc_spike1_multirun_runner.py` | Runs poc_spike1_errorprobe_repro.py N more times (as a subprocess, unmodified), |
| `research/spikes/poc_spike1_multirun_summary.json` |  |
| `research/spikes/poc_spike1_rescore.py` | Rescores the 5 already-collected real Spike 1 runs (poc_spike1_run{1..5} |
| `research/spikes/poc_spike1_run1_output.json` |  |
| `research/spikes/poc_spike1_run2_output.json` |  |
| `research/spikes/poc_spike1_run3_output.json` |  |
| `research/spikes/poc_spike1_run4_output.json` |  |
| `research/spikes/poc_spike1_run5_output.json` |  |
| `research/spikes/poc_spike2_crewai_toy.py` | POC Spike 2 — instrument one toy multi-agent workflow in CrewAI. |
| `research/spikes/poc_spike2_trace_output.json` |  |
| `research/spikes/poc_spike3_fault_injection.py` | POC Spike 3 — inject one controlled fault into the toy CrewAI workflow and |
| `research/spikes/poc_spike3_fault_injection_output.json` |  |
| `research/spikes/poc_spike3b_fault_injection_v2.py` | POC Spike 3, take 2 -- fixes the two problems the first run surfaced: |
| `research/spikes/poc_spike3b_output.json` |  |
| `research/spikes/poc_spike4_silent_failure_detector.py` | POC Spike 4 -- the one that was actually missing: does a rule-based |
| `research/spikes/poc_spike4_silent_failure_output.json` |  |
| `research/spikes/poc_spike4b_mechanism_output.json` |  |
| `research/spikes/poc_spike4b_mechanism_test.py` | POC Spike 4b -- the direct mechanism test, committed. |
| `research/spikes/poc_spike5_counterfactual_replay.py` | POC Spike 5 — Counterfactual replay engine (minimal mechanism test) |
| `research/spikes/poc_spike5_output.json` |  |
| `research/spikes/poc_spike6_cyclic_graph.py` | POC Spike 6 — Cyclic/dynamic graph support (extension #3 in the frozen 14) |
| `research/spikes/poc_spike6_output.json` |  |
| `research/spikes/poc_spike7_output.json` |  |
| `research/spikes/poc_spike7_preventive_classifier.py` | POC Spike 7 — Preventive clarification classifier (extension #5 in the frozen 14) |
| `research/spikes/poc_spike8_output.json` |  |
| `research/spikes/poc_spike8_repair_agent.py` | POC Spike 8 -- Repair Agent (minimal generation test) |
| `research/spikes/README.md` | Research: proposal-stage spikes |
| `research/spikes/silent-failure-detection-strategies.md` | Silent-Failure Detection Implementation & General Multi-Agent Testing Strategies |
| `research/spikes/whowhen_data/1.json` |  |
| `research/spikes/whowhen_data/2.json` |  |
| `research/spikes/whowhen_data/3.json` |  |
| `research/spikes/whowhen_data/4.json` |  |
| `research/spikes/whowhen_data/5.json` |  |
| `research/spikes/whowhen_data/6.json` |  |
| `research/spikes/whowhen_data/7.json` |  |
| `research/spikes/whowhen_data/8.json` |  |

## data  (active (raw/ read-only))

| Path | Title / description |
|---|---|
| `data/cassettes/math_crew_v1.json` |  |
| `data/cassettes/record.log` |  |
| `data/cassettes/refund_desk_v1.json` |  |
| `data/datasets.md` | Granite — Datasets |
| `data/DOWNLOAD.md` | Datasets — provenance, licensing, and retrieval |
| `data/raw/agentracer_full/` | third-party dataset: 904 files, 18.5 MB (not listed per file) |
| `data/raw/gaia_official/` | third-party dataset: 7 files, 0.3 MB (not listed per file) |
| `data/raw/gsm8k/` | third-party dataset: 2 files, 2.7 MB (not listed per file) |
| `data/raw/math/` | third-party dataset: 2 files, 4.8 MB (not listed per file) |
| `data/raw/mbppplus/` | third-party dataset: 4 files, 4.8 MB (not listed per file) |
| `data/raw/taubench_retail/` | third-party dataset: 33 files, 3.3 MB (not listed per file) |
| `data/raw/whowhen_full/` | third-party dataset: 200 files, 10.9 MB (not listed per file) |
| `data/README.md` | data |
| `data/seed/gsm8k_v1/problems.json` |  |
| `data/seed/gsm8k_v1/README.md` | gsm8k_v1 (truth snapshot) |
| `data/seed/taubench_retail_v1/LICENSE.txt` |  |
| `data/seed/taubench_retail_v1/orders.json` |  |
| `data/seed/taubench_retail_v1/products.json` |  |
| `data/seed/taubench_retail_v1/README.md` | taubench_retail_v1 (truth snapshot) |
| `data/seed/taubench_retail_v1/users.json` |  |

## apps  (active (code))

| Path | Title / description |
|---|---|
| `apps/api/.gitignore` |  |
| `apps/api/.granite/granite.db` |  |
| `apps/api/.mypy_cache/.gitignore` |  |
| `apps/api/.mypy_cache/3.11/cache.0.db` |  |
| `apps/api/.mypy_cache/3.11/cache.1.db` |  |
| `apps/api/.mypy_cache/3.11/cache.10.db` |  |
| `apps/api/.mypy_cache/3.11/cache.11.db` |  |
| `apps/api/.mypy_cache/3.11/cache.12.db` |  |
| `apps/api/.mypy_cache/3.11/cache.13.db` |  |
| `apps/api/.mypy_cache/3.11/cache.14.db` |  |
| `apps/api/.mypy_cache/3.11/cache.15.db` |  |
| `apps/api/.mypy_cache/3.11/cache.2.db` |  |
| `apps/api/.mypy_cache/3.11/cache.3.db` |  |
| `apps/api/.mypy_cache/3.11/cache.4.db` |  |
| `apps/api/.mypy_cache/3.11/cache.5.db` |  |
| `apps/api/.mypy_cache/3.11/cache.6.db` |  |
| `apps/api/.mypy_cache/3.11/cache.7.db` |  |
| `apps/api/.mypy_cache/3.11/cache.8.db` |  |
| `apps/api/.mypy_cache/3.11/cache.9.db` |  |
| `apps/api/.mypy_cache/CACHEDIR.TAG` |  |
| `apps/api/.pytest_cache/.gitignore` |  |
| `apps/api/.pytest_cache/CACHEDIR.TAG` |  |
| `apps/api/.pytest_cache/README.md` | pytest cache directory # |
| `apps/api/.pytest_cache/v/cache/lastfailed` |  |
| `apps/api/.pytest_cache/v/cache/nodeids` |  |
| `apps/api/.ruff_cache/.gitignore` |  |
| `apps/api/.ruff_cache/0.16.10/15968063783077848150` |  |
| `apps/api/.ruff_cache/0.16.10/5024141415621706587` |  |
| `apps/api/.ruff_cache/CACHEDIR.TAG` |  |
| `apps/api/granite_api.egg-info/dependency_links.txt` |  |
| `apps/api/granite_api.egg-info/PKG-INFO` |  |
| `apps/api/granite_api.egg-info/requires.txt` |  |
| `apps/api/granite_api.egg-info/SOURCES.txt` |  |
| `apps/api/granite_api.egg-info/top_level.txt` |  |
| `apps/api/granite_api/__init__.py` | Granite application layer: HTTP API, persistence and background jobs around granite_core. |
| `apps/api/granite_api/config.py` | Runtime configuration, read once from environment variables (twelve-factor). No secrets have defaults. |
| `apps/api/granite_api/db.py` | Engine and session factory. SQLite by default; any SQLAlchemy URL (e.g. PostgreSQL) works. |
| `apps/api/granite_api/errors.py` | RFC 7807 problem responses: every error the API returns has the same shape and never leaks internals. |
| `apps/api/granite_api/jobs.py` | Background jobs: a small thread pool with a persisted job row for progress and crash recovery. |
| `apps/api/granite_api/llm_factory.py` | Choose how model answers are produced: live (Ollama or a hosted endpoint) or recorded (saved answers). |
| `apps/api/granite_api/main.py` | Application factory: wires settings, database, job runner, middleware and routes. |
| `apps/api/granite_api/models.py` | Database tables (master plan 14.6). Evidence and audit rows are append-only: the API has no update path. |
| `apps/api/granite_api/providers.py` | Network LLM providers (infrastructure layer): Ollama and any OpenAI-compatible endpoint. |
| `apps/api/granite_api/registry.py` | Workflows the API can run. Adding a workflow means adding one entry here (the core stays unchanged). |
| `apps/api/granite_api/routes.py` | HTTP endpoints. Handlers stay thin: validation here, behaviour in services. |
| `apps/api/granite_api/schemas.py` | Request and response models (they also drive the OpenAPI documentation at /docs). |
| `apps/api/granite_api/services/__init__.py` | Use cases of the application layer: runs, analysis, experiments, reviews and reports. |
| `apps/api/granite_api/services/analysis.py` | After a run: persist the trace, run the checks, open findings, rank origin hypotheses, record evidence. |
| `apps/api/granite_api/services/batches.py` | Fault Lab: generate many runs (chosen faults and clean runs on chosen example tasks) in one action (F12). |
| `apps/api/granite_api/services/checks.py` | Check editor (F3): write a check, try it on a stored run, save it as a new version, switch it off. |
| `apps/api/granite_api/services/common.py` | Shared persistence helpers: evidence, audit log, finding transitions. |
| `apps/api/granite_api/services/connections.py` | Connections to Arize Phoenix and Langfuse: import traces, send runs, write verdicts back (F13, ADR-012). |
| `apps/api/granite_api/services/definitions.py` | The workflow definition that applies to a run: the code's checks, the check editor's versions, the run's own c |
| `apps/api/granite_api/services/evaluations.py` | Evaluation results: the benchmark harness's result files, served read-only to the Evaluation page (F20 v0). |
| `apps/api/granite_api/services/experiments.py` | Verification experiments: replay from a hypothesised step with and without the fix, decide with VR-1. |
| `apps/api/granite_api/services/imports.py` | Trace import from a file (F10): a Granite Trace v1 document, or a Who&When failure log converted on the way in |
| `apps/api/granite_api/services/investigations.py` | Investigate: verify a finding's ranked suspects in order until one is confirmed or the budget is spent. |
| `apps/api/granite_api/services/privacy.py` | Redaction before storage (FR-SEC-01, defect D-07): what is stored is tokenised; originals sit in a separate va |
| `apps/api/granite_api/services/recovery.py` | Fix suggestion (F15) and recovered run (F16). |
| `apps/api/granite_api/services/regression.py` | Regression export: a confirmed finding becomes a case file and a pytest module, downloaded as one zip (F17). |
| `apps/api/granite_api/services/report.py` | A plain-text investigation report for one finding (Markdown), built only from stored records. |
| `apps/api/granite_api/services/report_pdf.py` | The finding report as PDF (F8). Same content as the Markdown report, laid out for printing and attaching. |
| `apps/api/granite_api/services/reviews.py` | Human review: the analyst accepts or rejects a finding and closes it. Every decision is recorded. |
| `apps/api/granite_api/services/runs.py` | Create runs and execute them in the background. |
| `apps/api/granite_api/views.py` | Turn database rows into API response objects (derived fields live here, not in the tables). |
| `apps/api/pyproject.toml` |  |
| `apps/api/README.md` | granite_api |
| `apps/api/tests/__init__.py` |  |
| `apps/api/tests/conftest.py` | API test fixtures. Tests run in recorded mode on the committed cassette: deterministic, no model needed. |
| `apps/api/tests/test_check_editor.py` | Check editor (F3): versioned checks, validation, dry runs, and that saved versions apply to new runs. |
| `apps/api/tests/test_fyp1_final_features.py` | FYP-1 Final features through the HTTP API: Investigate, regression export, Fault Lab batches, evaluation resul |
| `apps/api/tests/test_imports.py` | Trace import from a file (F10): Granite Trace v1 and Who&When logs. |
| `apps/api/tests/test_integrations.py` | Phoenix and Langfuse integration through the HTTP API (F13): connect, send, import, verify, write back. |
| `apps/api/tests/test_journeys.py` | End-to-end journeys through the HTTP API (SYS-CORE J1/J2): run, detect, trace, verify, review, report. |
| `apps/api/tests/test_platform.py` | Validation, errors, security, resilience (SYS-ERR, NFR-SEC, NFR-REL). |
| `apps/api/tests/test_providers.py` | Live model providers against a local stub server (no real model needed). |
| `apps/api/tests/test_recovery.py` | Fix suggestion (F15) and recovered run (F16). |
| `apps/api/tests/test_redaction.py` | Redaction before storage (FR-SEC-01, defect D-07): stored copies carry tokens, replays still use the originals |
| `apps/api/tests/test_requirements.py` | Acceptance criteria of the Mid-1 functional requirements (master plan section 15), one test per requirement. |
| `apps/README.md` | apps |
| `apps/web/.gitignore` |  |
| `apps/web/e2e/demo.video.ts` |  |
| `apps/web/e2e/journey.e2e.ts` |  |
| `apps/web/eslint.config.js` |  |
| `apps/web/FRONTEND_DESIGN_ROADMAP.md` | Granite frontend design roadmap |
| `apps/web/index.html` | Granite · Agent observability and root-cause workbench |
| `apps/web/package-lock.json` |  |
| `apps/web/package.json` |  |
| `apps/web/playwright.config.ts` |  |
| `apps/web/playwright.video.config.ts` |  |
| `apps/web/README.md` | web |
| `apps/web/src/api.ts` |  |
| `apps/web/src/App.tsx` |  |
| `apps/web/src/components/CheckDetail.tsx` |  |
| `apps/web/src/components/EvidenceLedger.tsx` |  |
| `apps/web/src/components/Filters.tsx` |  |
| `apps/web/src/components/FixTools.tsx` |  |
| `apps/web/src/components/Graph.tsx` |  |
| `apps/web/src/components/ImportFile.tsx` |  |
| `apps/web/src/components/Outcome.tsx` |  |
| `apps/web/src/components/Platforms.tsx` |  |
| `apps/web/src/components/QuickLook.tsx` |  |
| `apps/web/src/components/Replay.tsx` |  |
| `apps/web/src/components/StepInspector.tsx` |  |
| `apps/web/src/components/StudioPreview.tsx` |  |
| `apps/web/src/components/ui.tsx` |  |
| `apps/web/src/components/Verify.tsx` |  |
| `apps/web/src/components/Vr1Explorer.tsx` |  |
| `apps/web/src/delivery.ts` |  |
| `apps/web/src/format.ts` |  |
| `apps/web/src/hooks.ts` |  |
| `apps/web/src/lib/lifecycle.ts` |  |
| `apps/web/src/lib/vr1.ts` |  |
| `apps/web/src/main.tsx` |  |
| `apps/web/src/pages/Checks.tsx` |  |
| `apps/web/src/pages/Connections.tsx` |  |
| `apps/web/src/pages/Evaluation.tsx` |  |
| `apps/web/src/pages/Evidence.tsx` |  |
| `apps/web/src/pages/FindingDetail.tsx` |  |
| `apps/web/src/pages/Guide.tsx` |  |
| `apps/web/src/pages/Home.tsx` |  |
| `apps/web/src/pages/Lab.tsx` |  |
| `apps/web/src/pages/NewRun.tsx` |  |
| `apps/web/src/pages/RunDetail.tsx` |  |
| `apps/web/src/pages/Runs.tsx` |  |
| `apps/web/src/pages/StyleGuide.tsx` |  |
| `apps/web/src/styles.css` |  |
| `apps/web/src/styles/base.css` |  |
| `apps/web/src/styles/components.css` |  |
| `apps/web/src/styles/graph.css` |  |
| `apps/web/src/styles/pages/evidence.css` |  |
| `apps/web/src/styles/pages/finding.css` |  |
| `apps/web/src/styles/pages/guide.css` |  |
| `apps/web/src/styles/pages/home.css` |  |
| `apps/web/src/styles/pages/lab.css` |  |
| `apps/web/src/styles/pages/run.css` |  |
| `apps/web/src/styles/pages/studio.css` |  |
| `apps/web/src/styles/pages/styleguide.css` |  |
| `apps/web/src/styles/shell.css` |  |
| `apps/web/src/styles/tokens.css` |  |
| `apps/web/src/types.ts` |  |
| `apps/web/test-results/.last-run.json` |  |
| `apps/web/test-results/demo.video.ts-Granite-FYP-1-Final-demonstration/video.webm` |  |
| `apps/web/tests/a11y.test.tsx` |  |
| `apps/web/tests/connections.test.tsx` |  |
| `apps/web/tests/evidence.test.tsx` |  |
| `apps/web/tests/final-features.test.tsx` |  |
| `apps/web/tests/finding.test.tsx` |  |
| `apps/web/tests/fixtures.ts` |  |
| `apps/web/tests/graph.test.tsx` |  |
| `apps/web/tests/helpers.ts` |  |
| `apps/web/tests/home.test.tsx` |  |
| `apps/web/tests/lib.test.ts` |  |
| `apps/web/tests/pages.test.tsx` |  |
| `apps/web/tests/planned-scope.test.tsx` |  |
| `apps/web/tests/presentation.test.tsx` |  |
| `apps/web/tests/requirements.test.tsx` |  |
| `apps/web/tests/run.test.tsx` |  |
| `apps/web/tests/setup.ts` |  |
| `apps/web/tests/shell.test.tsx` |  |
| `apps/web/tests/studio.test.tsx` |  |
| `apps/web/tests/unit.test.ts` |  |
| `apps/web/tests/verification.test.tsx` |  |
| `apps/web/tsconfig.json` |  |
| `apps/web/vite.config.ts` |  |

## packages  (active (code))

| Path | Title / description |
|---|---|
| `packages/granite_connectors/.coverage` |  |
| `packages/granite_connectors/.gitignore` |  |
| `packages/granite_connectors/.mypy_cache/.gitignore` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.0.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.1.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.10.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.11.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.12.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.13.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.14.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.15.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.2.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.3.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.4.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.5.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.6.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.7.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.8.db` |  |
| `packages/granite_connectors/.mypy_cache/3.11/cache.9.db` |  |
| `packages/granite_connectors/.mypy_cache/CACHEDIR.TAG` |  |
| `packages/granite_connectors/.ruff_cache/.gitignore` |  |
| `packages/granite_connectors/.ruff_cache/0.16.10/14052920617289476040` |  |
| `packages/granite_connectors/.ruff_cache/0.16.10/17825870444918505147` |  |
| `packages/granite_connectors/.ruff_cache/CACHEDIR.TAG` |  |
| `packages/granite_connectors/granite_connectors/__init__.py` | Granite connectors: bring traces in from observability platforms and send verdicts back. |
| `packages/granite_connectors/granite_connectors/export.py` | Turn a Granite trace into neutral spans, so a run can be sent to an observability platform and read back exact |
| `packages/granite_connectors/granite_connectors/http.py` | A small JSON-over-HTTP client with retries, built on the standard library so connectors add no dependencies. |
| `packages/granite_connectors/granite_connectors/langfuse.py` | Langfuse: read traces and observations, send Granite runs, and write verdicts back as scores. |
| `packages/granite_connectors/granite_connectors/mapping.py` | Map the spans of one third-party trace to Granite Trace v1, inferring who read what when nobody declared it. |
| `packages/granite_connectors/granite_connectors/phoenix.py` | Arize Phoenix: read spans, send Granite runs as spans, and write verdicts back as span annotations. |
| `packages/granite_connectors/granite_connectors/py.typed` |  |
| `packages/granite_connectors/granite_connectors/spans.py` | The neutral span record every source produces, and the profile that names a team's steps. |
| `packages/granite_connectors/granite_connectors/testing.py` | In-memory stand-ins for the Phoenix and Langfuse REST endpoints the connectors use. |
| `packages/granite_connectors/granite_connectors/whowhen.py` | Who&When converter: a failure log of the Who&When benchmark (ICML 2025, MIT licence) -> Granite Trace v1 (F10) |
| `packages/granite_connectors/pyproject.toml` |  |
| `packages/granite_connectors/README.md` | granite_connectors |
| `packages/granite_connectors/tests/__init__.py` |  |
| `packages/granite_connectors/tests/data/README.md` | Test data |
| `packages/granite_connectors/tests/data/whowhen_algorithm_1.json` |  |
| `packages/granite_connectors/tests/test_connectors.py` |  |
| `packages/granite_connectors/tests/test_whowhen.py` | Who&When converter (F10): logs become Granite traces; the human labels stay apart from the analysis. |
| `packages/granite_core/.coverage` |  |
| `packages/granite_core/.gitignore` |  |
| `packages/granite_core/.hypothesis/.gitignore` |  |
| `packages/granite_core/.hypothesis/constants/020e895fd6a059b4` |  |
| `packages/granite_core/.hypothesis/constants/0bbbdc3240b67114` |  |
| `packages/granite_core/.hypothesis/constants/0c1d2c1e474e9c0a` |  |
| `packages/granite_core/.hypothesis/constants/0ef890823c425a7c` |  |
| `packages/granite_core/.hypothesis/constants/11c6df82aeaf1dad` |  |
| `packages/granite_core/.hypothesis/constants/255267f11b6a5371` |  |
| `packages/granite_core/.hypothesis/constants/287c9005e8775b74` |  |
| `packages/granite_core/.hypothesis/constants/2a910b6c34d606bf` |  |
| `packages/granite_core/.hypothesis/constants/2d8bf7b9223e9a1a` |  |
| `packages/granite_core/.hypothesis/constants/3329e75fc0dd4421` |  |
| `packages/granite_core/.hypothesis/constants/3663731d667d476b` |  |
| `packages/granite_core/.hypothesis/constants/3a76c03500cf6ef4` |  |
| `packages/granite_core/.hypothesis/constants/3ba374c8c2a95358` |  |
| `packages/granite_core/.hypothesis/constants/3bc56cf83cd82956` |  |
| `packages/granite_core/.hypothesis/constants/3d49abf751a4aeef` |  |
| `packages/granite_core/.hypothesis/constants/3f95b6cd9cc047e7` |  |
| `packages/granite_core/.hypothesis/constants/42a91ee97a6bff67` |  |
| `packages/granite_core/.hypothesis/constants/4492b90790a254bf` |  |
| `packages/granite_core/.hypothesis/constants/45f0634bf80f7b3a` |  |
| `packages/granite_core/.hypothesis/constants/4c212f67d834a2cd` |  |
| `packages/granite_core/.hypothesis/constants/50af84d21bc8018e` |  |
| `packages/granite_core/.hypothesis/constants/52b10e8994eec85e` |  |
| `packages/granite_core/.hypothesis/constants/5402e99dccf2941a` |  |
| `packages/granite_core/.hypothesis/constants/5d3c6a64ac91e867` |  |
| `packages/granite_core/.hypothesis/constants/5fa806864b561dcf` |  |
| `packages/granite_core/.hypothesis/constants/62d0f744afb38256` |  |
| `packages/granite_core/.hypothesis/constants/6388c1642fcc15cf` |  |
| `packages/granite_core/.hypothesis/constants/63a4acdfbd5e8e3e` |  |
| `packages/granite_core/.hypothesis/constants/6485567c1222d2c4` |  |
| `packages/granite_core/.hypothesis/constants/66193284ddc06407` |  |
| `packages/granite_core/.hypothesis/constants/6793a01facf17843` |  |
| `packages/granite_core/.hypothesis/constants/6a098e7c21dea5c1` |  |
| `packages/granite_core/.hypothesis/constants/7a35ee7ede7d1ced` |  |
| `packages/granite_core/.hypothesis/constants/7ba9f0d97ebf4e10` |  |
| `packages/granite_core/.hypothesis/constants/7c7c0c8174dd4fcc` |  |
| `packages/granite_core/.hypothesis/constants/7e3c026441916e54` |  |
| `packages/granite_core/.hypothesis/constants/7feeb76f8151fc89` |  |
| `packages/granite_core/.hypothesis/constants/8acb7798546ec761` |  |
| `packages/granite_core/.hypothesis/constants/8bf5f64806a4bdf5` |  |
| `packages/granite_core/.hypothesis/constants/945bfc0e454b9541` |  |
| `packages/granite_core/.hypothesis/constants/97c3fe1be73ed427` |  |
| `packages/granite_core/.hypothesis/constants/a1ce94c4075112e5` |  |
| `packages/granite_core/.hypothesis/constants/a400ccb562c8f527` |  |
| `packages/granite_core/.hypothesis/constants/a6a3b430575dea54` |  |
| `packages/granite_core/.hypothesis/constants/af5f99b2160918e9` |  |
| `packages/granite_core/.hypothesis/constants/b1a103582fbe5438` |  |
| `packages/granite_core/.hypothesis/constants/b1bbb412c682c344` |  |
| `packages/granite_core/.hypothesis/constants/b7f605f97bb2c987` |  |
| `packages/granite_core/.hypothesis/constants/b92ff452507940eb` |  |
| `packages/granite_core/.hypothesis/constants/b930c3b22c299141` |  |
| `packages/granite_core/.hypothesis/constants/ba01687f0adc9f39` |  |
| `packages/granite_core/.hypothesis/constants/bb97c445387f61f2` |  |
| `packages/granite_core/.hypothesis/constants/bc3da858fe3b650a` |  |
| `packages/granite_core/.hypothesis/constants/bcd704d19fa66c84` |  |
| `packages/granite_core/.hypothesis/constants/bfb3523c69904364` |  |
| `packages/granite_core/.hypothesis/constants/c0c939932efa9a43` |  |
| `packages/granite_core/.hypothesis/constants/c26163d45006b466` |  |
| `packages/granite_core/.hypothesis/constants/c568580b452a98ed` |  |
| `packages/granite_core/.hypothesis/constants/ca0c5a85814efbd1` |  |
| `packages/granite_core/.hypothesis/constants/ceb13b2f3daa8d03` |  |
| `packages/granite_core/.hypothesis/constants/d37e5a8e268e283e` |  |
| `packages/granite_core/.hypothesis/constants/d67c149f915bd4a6` |  |
| `packages/granite_core/.hypothesis/constants/de0c498d4ef1db93` |  |
| `packages/granite_core/.hypothesis/constants/e953a9b4016e5ff1` |  |
| `packages/granite_core/.hypothesis/constants/e9f9eb24bf363cba` |  |
| `packages/granite_core/.hypothesis/constants/ebc9612c9cd9fbb1` |  |
| `packages/granite_core/.hypothesis/constants/ec851c84d5c7621b` |  |
| `packages/granite_core/.hypothesis/constants/f2223ac708804293` |  |
| `packages/granite_core/.hypothesis/constants/f38cf7678c21c679` |  |
| `packages/granite_core/.hypothesis/constants/f3fcee98dbf7914d` |  |
| `packages/granite_core/.hypothesis/constants/f3ff697dee19318c` |  |
| `packages/granite_core/.hypothesis/constants/f9429e97b0d8c4d2` |  |
| `packages/granite_core/.hypothesis/examples/04e6b3400353b141/7d0909f09d2bf1f5` |  |
| `packages/granite_core/.hypothesis/examples/04e6b3400353b141/df1b93c879a85422` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/1e8564ab213306ac` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/31584c90d73628a6` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/37470933fe877979` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/4451befc68619979` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/5180fde11d286015` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/653dd7da6c7619e3` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/6a9ff06428ccaafe` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/71676817b0fb0fd3` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/758dccf0a726be53` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/78998a20755b54b2` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/95f64473a0d9cce7` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/9745ea156c486e08` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/a0d5fc81a17d2719` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/cfe82c844ca15cac` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/d576c25b55e4d880` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/f212013e75285397` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/fce8fadca7e8e755` |  |
| `packages/granite_core/.hypothesis/examples/7d0909f09d2bf1f5/ff0ce391d22bdbdf` |  |
| `packages/granite_core/.hypothesis/examples/df1b93c879a85422/fe9bf3fc01789212` |  |
| `packages/granite_core/.hypothesis/tmp/tmp0jeles37` |  |
| `packages/granite_core/.hypothesis/tmp/tmp2063nnfj` |  |
| `packages/granite_core/.hypothesis/tmp/tmp2w5xc2ec` |  |
| `packages/granite_core/.hypothesis/tmp/tmp5f6drd3w` |  |
| `packages/granite_core/.hypothesis/tmp/tmp6eukmwtj` |  |
| `packages/granite_core/.hypothesis/tmp/tmp9kxitmpj` |  |
| `packages/granite_core/.hypothesis/tmp/tmpa29v7cpx` |  |
| `packages/granite_core/.hypothesis/tmp/tmpalc_r39q` |  |
| `packages/granite_core/.hypothesis/tmp/tmpb8wsgxwa` |  |
| `packages/granite_core/.hypothesis/tmp/tmpbgixarfu` |  |
| `packages/granite_core/.hypothesis/tmp/tmpbl3xty3d` |  |
| `packages/granite_core/.hypothesis/tmp/tmpcdioq8lv` |  |
| `packages/granite_core/.hypothesis/tmp/tmpcl2yse0b` |  |
| `packages/granite_core/.hypothesis/tmp/tmpf5s3t9me` |  |
| `packages/granite_core/.hypothesis/tmp/tmpfpjmdxav` |  |
| `packages/granite_core/.hypothesis/tmp/tmpfywdfl1u` |  |
| `packages/granite_core/.hypothesis/tmp/tmpi4bc57em` |  |
| `packages/granite_core/.hypothesis/tmp/tmpihphwa9u` |  |
| `packages/granite_core/.hypothesis/tmp/tmpjgmz8m71` |  |
| `packages/granite_core/.hypothesis/tmp/tmplmcx_slk` |  |
| `packages/granite_core/.hypothesis/tmp/tmpmmayxqll` |  |
| `packages/granite_core/.hypothesis/tmp/tmpnukno1to` |  |
| `packages/granite_core/.hypothesis/tmp/tmppa2wg869` |  |
| `packages/granite_core/.hypothesis/tmp/tmppfymygsh` |  |
| `packages/granite_core/.hypothesis/tmp/tmppxfclsup` |  |
| `packages/granite_core/.hypothesis/tmp/tmpqi1o6gdm` |  |
| `packages/granite_core/.hypothesis/tmp/tmprdzjc177` |  |
| `packages/granite_core/.hypothesis/tmp/tmprwwod5xx` |  |
| `packages/granite_core/.hypothesis/tmp/tmpry8unrs5` |  |
| `packages/granite_core/.hypothesis/tmp/tmpsi9t9dw9` |  |
| `packages/granite_core/.hypothesis/tmp/tmpt1flvw8a` |  |
| `packages/granite_core/.hypothesis/tmp/tmpt5l4x68p` |  |
| `packages/granite_core/.hypothesis/tmp/tmptrnyhus5` |  |
| `packages/granite_core/.hypothesis/tmp/tmpu6uq97_r` |  |
| `packages/granite_core/.hypothesis/tmp/tmpuis590_b` |  |
| `packages/granite_core/.hypothesis/tmp/tmpusaa32c7` |  |
| `packages/granite_core/.hypothesis/tmp/tmpuxtemasb` |  |
| `packages/granite_core/.hypothesis/tmp/tmpvucsphdi` |  |
| `packages/granite_core/.hypothesis/tmp/tmpvz_oskhf` |  |
| `packages/granite_core/.hypothesis/tmp/tmpyhohe3ni` |  |
| `packages/granite_core/.hypothesis/tmp/tmpyt1osovu` |  |
| `packages/granite_core/.hypothesis/unicode_data/14.0.0/charmap.json.gz` |  |
| `packages/granite_core/.hypothesis/unicode_data/14.0.0/codec-v2-utf-8.json.gz` |  |
| `packages/granite_core/.mypy_cache/.gitignore` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.0.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.1.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.10.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.11.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.12.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.13.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.14.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.15.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.2.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.3.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.4.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.5.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.6.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.7.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.8.db` |  |
| `packages/granite_core/.mypy_cache/3.11/cache.9.db` |  |
| `packages/granite_core/.mypy_cache/CACHEDIR.TAG` |  |
| `packages/granite_core/.pytest_cache/.gitignore` |  |
| `packages/granite_core/.pytest_cache/CACHEDIR.TAG` |  |
| `packages/granite_core/.pytest_cache/README.md` | pytest cache directory # |
| `packages/granite_core/.pytest_cache/v/cache/lastfailed` |  |
| `packages/granite_core/.pytest_cache/v/cache/nodeids` |  |
| `packages/granite_core/.ruff_cache/.gitignore` |  |
| `packages/granite_core/.ruff_cache/0.16.10/1591826907476895436` |  |
| `packages/granite_core/.ruff_cache/0.16.10/17698139587042743309` |  |
| `packages/granite_core/.ruff_cache/0.16.10/8678718570740420154` |  |
| `packages/granite_core/.ruff_cache/CACHEDIR.TAG` |  |
| `packages/granite_core/granite_core.egg-info/dependency_links.txt` |  |
| `packages/granite_core/granite_core.egg-info/PKG-INFO` |  |
| `packages/granite_core/granite_core.egg-info/requires.txt` |  |
| `packages/granite_core/granite_core.egg-info/SOURCES.txt` |  |
| `packages/granite_core/granite_core.egg-info/top_level.txt` |  |
| `packages/granite_core/granite_core/__init__.py` | Granite core: pure-Python library (no web, no database, no network). |
| `packages/granite_core/granite_core/attribution.py` | Deterministic value-provenance attribution (master plan 21.4; FR-ATT-01/02). |
| `packages/granite_core/granite_core/checks.py` | Checks engine: executable rules over a trace (FR-CHK-01..06). |
| `packages/granite_core/granite_core/dsl.py` | Safe expression language for checks (ADR-004: AST whitelist, never ``eval``). |
| `packages/granite_core/granite_core/evidence.py` | Evidence records: typed, hashed, append-only (master plan 14.5). |
| `packages/granite_core/granite_core/experiment.py` | Verification experiment: N replays with the intervention, M controls without it (FR-VER-01..05, VR-1). |
| `packages/granite_core/granite_core/interventions.py` | Check-derived interventions: the correct value for a replay comes from the check that failed (ADR-011). |
| `packages/granite_core/granite_core/investigation.py` | Verified attribution: verify ranked suspects in order until one is confirmed or the replay budget runs out. |
| `packages/granite_core/granite_core/lifecycle.py` | Finding lifecycle as a state machine (master plan 13.3; FR-REV-02). Illegal transitions raise. |
| `packages/granite_core/granite_core/lineage.py` | Lineage graph over a trace: who read what from whom (derived from each step's ``reads``). |
| `packages/granite_core/granite_core/llm.py` | LLM provider interface and the offline record/replay providers (master plan 21.2; FR-RUN-03/04). |
| `packages/granite_core/granite_core/py.typed` |  |
| `packages/granite_core/granite_core/redaction.py` | PII redaction before anything is stored (FR-SEC-01, NFR-08, defect D-07). Idempotent. |
| `packages/granite_core/granite_core/regression.py` | Regression export: turn a confirmed finding into a test that fails until its cause is fixed (FR-EXP-01, F17). |
| `packages/granite_core/granite_core/repair.py` | Fix suggestion (F15): a language model proposes a correction for a suspect step; VR-1 decides whether it works |
| `packages/granite_core/granite_core/runner.py` | Workflow runner: executes a workflow definition and records a Granite trace; re-executes for replay. |
| `packages/granite_core/granite_core/trace.py` | Granite Trace v1: the input contract for runs, imports and the SDK (master plan 22.4). |
| `packages/granite_core/granite_core/verification.py` | Controlled-replay verification, protocol VR-1 (master plan 14.4 and 21.5; FR-VER-01..04). |
| `packages/granite_core/pyproject.toml` |  |
| `packages/granite_core/README.md` | granite_core |
| `packages/granite_core/schema/granite-trace-v1.schema.json` |  |
| `packages/granite_core/tests/__init__.py` |  |
| `packages/granite_core/tests/conftest.py` | Shared fixtures: a small refund-style trace built by hand (no LLM), with a tiny source of truth. |
| `packages/granite_core/tests/test_attribution.py` | Provenance attribution: golden traces, clean runs, metamorphic invariances, determinism (TC-ATT-01..05). |
| `packages/granite_core/tests/test_dsl.py` | Check-expression language: behaviour, and the malicious-expression suite (TC-CHK-04, TC-CHK-SEC). |
| `packages/granite_core/tests/test_experiment.py` | Verification experiment orchestration on a toy workflow (TC-VER-01..05). |
| `packages/granite_core/tests/test_interventions_and_investigation.py` | Check-derived interventions (ADR-011) and the investigation stop rule. |
| `packages/granite_core/tests/test_lifecycle_evidence_redaction_llm.py` | Lifecycle state machine (TC-REV-01), evidence hashing, redaction (TC-SEC-03), LLM cassettes. |
| `packages/granite_core/tests/test_runner.py` | Workflow runner: recorded inputs/lineage, faults, error handling, replay freezing (TC-RUN-01..04, TC-VER-03). |
| `packages/granite_core/tests/test_schema.py` | The published Granite Trace v1 schema must match the model; example traces must validate against it. |
| `packages/granite_core/tests/test_trace_and_checks.py` | Trace contract (TC-IMP) and checks engine (TC-CHK-01..06). |
| `packages/granite_core/tests/test_verification.py` | Verification protocol VR-1 (TC-VER-01..06): verdict decision table, CI, regression guard, replay planning. |
| `packages/granite_sdk/.mypy_cache/.gitignore` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.0.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.1.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.10.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.11.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.12.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.13.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.14.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.15.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.2.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.3.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.4.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.5.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.6.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.7.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.8.db` |  |
| `packages/granite_sdk/.mypy_cache/3.11/cache.9.db` |  |
| `packages/granite_sdk/.mypy_cache/CACHEDIR.TAG` |  |
| `packages/granite_sdk/.ruff_cache/.gitignore` |  |
| `packages/granite_sdk/.ruff_cache/0.16.10/13583005660136982866` |  |
| `packages/granite_sdk/.ruff_cache/0.16.10/5284744425223660959` |  |
| `packages/granite_sdk/.ruff_cache/CACHEDIR.TAG` |  |
| `packages/granite_sdk/granite_sdk.egg-info/dependency_links.txt` |  |
| `packages/granite_sdk/granite_sdk.egg-info/PKG-INFO` |  |
| `packages/granite_sdk/granite_sdk.egg-info/requires.txt` |  |
| `packages/granite_sdk/granite_sdk.egg-info/SOURCES.txt` |  |
| `packages/granite_sdk/granite_sdk.egg-info/top_level.txt` |  |
| `packages/granite_sdk/granite_sdk/__init__.py` | Granite SDK: record traces from your own agents, and run LangGraph workflows under Granite (master plan F13). |
| `packages/granite_sdk/granite_sdk/langgraph.py` | LangGraph adapter (F13): trace a LangGraph run, run its nodes under Granite for replay, and fork a checkpoint. |
| `packages/granite_sdk/granite_sdk/py.typed` |  |
| `packages/granite_sdk/granite_sdk/tracer.py` | Record a Granite Trace v1 from your own agents, and send it to a Granite server (F13). |
| `packages/granite_sdk/pyproject.toml` |  |
| `packages/granite_sdk/tests/__init__.py` |  |
| `packages/granite_sdk/tests/test_sdk.py` | SDK tracer and LangGraph adapter (F13). |
| `packages/README.md` | packages |

## workflows  (active (code))

| Path | Title / description |
|---|---|
| `workflows/math_crew/.mypy_cache/.gitignore` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.0.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.1.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.10.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.11.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.12.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.13.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.14.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.15.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.2.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.3.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.4.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.5.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.6.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.7.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.8.db` |  |
| `workflows/math_crew/.mypy_cache/3.11/cache.9.db` |  |
| `workflows/math_crew/.mypy_cache/CACHEDIR.TAG` |  |
| `workflows/math_crew/.ruff_cache/.gitignore` |  |
| `workflows/math_crew/.ruff_cache/0.16.10/13235814548243184753` |  |
| `workflows/math_crew/.ruff_cache/0.16.10/6763777136490350451` |  |
| `workflows/math_crew/.ruff_cache/CACHEDIR.TAG` |  |
| `workflows/math_crew/granite_math_crew.egg-info/dependency_links.txt` |  |
| `workflows/math_crew/granite_math_crew.egg-info/PKG-INFO` |  |
| `workflows/math_crew/granite_math_crew.egg-info/requires.txt` |  |
| `workflows/math_crew/granite_math_crew.egg-info/SOURCES.txt` |  |
| `workflows/math_crew/granite_math_crew.egg-info/top_level.txt` |  |
| `workflows/math_crew/math_crew/__init__.py` | Math Crew: Granite's second system under test, on GSM8K word problems (master plan F11). |
| `workflows/math_crew/math_crew/definition.py` | Math Crew workflow definition: steps with their reads, and the checks against the GSM8K reference answer. |
| `workflows/math_crew/math_crew/faults.py` | Fault operators for Math Crew: deterministic, no model involved, each in a different place. |
| `workflows/math_crew/math_crew/prompts/planner_v1.md` | You plan the calculation for a grade-school maths word problem. |
| `workflows/math_crew/math_crew/prompts/reader_v1.md` | You read a grade-school maths word problem and list every quantity it gives. |
| `workflows/math_crew/math_crew/prompts/writer_v1.md` | You write the final answer to a grade-school maths word problem in one short sentence. |
| `workflows/math_crew/math_crew/py.typed` |  |
| `workflows/math_crew/math_crew/steps.py` | The four Math Crew steps. Each takes a :class:`StepContext` and returns the step's outputs. |
| `workflows/math_crew/math_crew/store.py` | GSM8K problems and the Math Crew's source of truth: the reference answer of each problem, and safe arithmetic. |
| `workflows/math_crew/pyproject.toml` |  |
| `workflows/math_crew/README.md` | Math Crew |
| `workflows/math_crew/tests/__init__.py` |  |
| `workflows/math_crew/tests/test_math_crew.py` | Math Crew: safe calculator, source of truth, faults and the checks that catch them (scripted model, no network |
| `workflows/README.md` | workflows |
| `workflows/refund_desk/.coverage` |  |
| `workflows/refund_desk/.gitignore` |  |
| `workflows/refund_desk/.mypy_cache/.gitignore` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.0.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.1.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.10.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.11.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.12.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.13.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.14.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.15.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.2.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.3.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.4.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.5.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.6.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.7.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.8.db` |  |
| `workflows/refund_desk/.mypy_cache/3.11/cache.9.db` |  |
| `workflows/refund_desk/.mypy_cache/CACHEDIR.TAG` |  |
| `workflows/refund_desk/.pytest_cache/.gitignore` |  |
| `workflows/refund_desk/.pytest_cache/CACHEDIR.TAG` |  |
| `workflows/refund_desk/.pytest_cache/README.md` | pytest cache directory # |
| `workflows/refund_desk/.pytest_cache/v/cache/lastfailed` |  |
| `workflows/refund_desk/.pytest_cache/v/cache/nodeids` |  |
| `workflows/refund_desk/.ruff_cache/.gitignore` |  |
| `workflows/refund_desk/.ruff_cache/0.16.10/522290885705756486` |  |
| `workflows/refund_desk/.ruff_cache/0.16.10/8217500986177348845` |  |
| `workflows/refund_desk/.ruff_cache/CACHEDIR.TAG` |  |
| `workflows/refund_desk/granite_refund_desk.egg-info/dependency_links.txt` |  |
| `workflows/refund_desk/granite_refund_desk.egg-info/PKG-INFO` |  |
| `workflows/refund_desk/granite_refund_desk.egg-info/requires.txt` |  |
| `workflows/refund_desk/granite_refund_desk.egg-info/SOURCES.txt` |  |
| `workflows/refund_desk/granite_refund_desk.egg-info/top_level.txt` |  |
| `workflows/refund_desk/pyproject.toml` |  |
| `workflows/refund_desk/README.md` | refund_desk |
| `workflows/refund_desk/refund_desk/__init__.py` | Refund Desk: Granite's first system under test (master plan 21.3). |
| `workflows/refund_desk/refund_desk/definition.py` | Refund Desk workflow definition: steps and their declared reads, checks, and repair rules. |
| `workflows/refund_desk/refund_desk/faults.py` | Fault operators for Refund Desk. Faults are rule-based and deterministic: no LLM is involved. |
| `workflows/refund_desk/refund_desk/prompts/calculator_v1.md` | You are a refund calculator. You are given the items to refund with their prices. |
| `workflows/refund_desk/refund_desk/prompts/intake_v1.md` | You extract a refund request from a customer's message. |
| `workflows/refund_desk/refund_desk/prompts/writer_v1.md` | You write a short, polite customer-service message of at most two sentences. |
| `workflows/refund_desk/refund_desk/py.typed` |  |
| `workflows/refund_desk/refund_desk/steps.py` | The five Refund Desk steps. Each takes a :class:`StepContext` and returns the step's outputs. |
| `workflows/refund_desk/refund_desk/store.py` | Retail data: the Refund Desk's customers/orders and, independently, Granite's source of truth. |
| `workflows/refund_desk/tests/__init__.py` |  |
| `workflows/refund_desk/tests/conftest.py` | A deterministic stand-in for the language model that reads the three Refund Desk prompts. |
| `workflows/refund_desk/tests/test_faults_and_verification.py` | Fault injection, detection, attribution and verification on the real workflow definition (TC-FLT, TC-VER). |
| `workflows/refund_desk/tests/test_regression_export.py` | Regression export on the real workflow: the exported test fails while the cause is present (TC-EXP). |
| `workflows/refund_desk/tests/test_store_and_steps.py` | Source of truth, policy rules and step parsing (TC-WF-*). |
| `workflows/refund_desk_langgraph/.mypy_cache/.gitignore` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.0.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.1.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.10.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.11.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.12.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.13.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.14.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.15.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.2.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.3.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.4.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.5.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.6.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.7.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.8.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/3.11/cache.9.db` |  |
| `workflows/refund_desk_langgraph/.mypy_cache/CACHEDIR.TAG` |  |
| `workflows/refund_desk_langgraph/.ruff_cache/.gitignore` |  |
| `workflows/refund_desk_langgraph/.ruff_cache/0.16.10/11551711348839804167` |  |
| `workflows/refund_desk_langgraph/.ruff_cache/0.16.10/17211009272380928335` |  |
| `workflows/refund_desk_langgraph/.ruff_cache/CACHEDIR.TAG` |  |
| `workflows/refund_desk_langgraph/granite_refund_desk_langgraph.egg-info/dependency_links.txt` |  |
| `workflows/refund_desk_langgraph/granite_refund_desk_langgraph.egg-info/PKG-INFO` |  |
| `workflows/refund_desk_langgraph/granite_refund_desk_langgraph.egg-info/requires.txt` |  |
| `workflows/refund_desk_langgraph/granite_refund_desk_langgraph.egg-info/SOURCES.txt` |  |
| `workflows/refund_desk_langgraph/granite_refund_desk_langgraph.egg-info/top_level.txt` |  |
| `workflows/refund_desk_langgraph/pyproject.toml` |  |
| `workflows/refund_desk_langgraph/README.md` | Refund Desk on LangGraph |
| `workflows/refund_desk_langgraph/refund_desk_langgraph/__init__.py` | Refund Desk on LangGraph: the five Refund Desk agents wired as a LangGraph graph (master plan F13). |
| `workflows/refund_desk_langgraph/refund_desk_langgraph/graph.py` | Refund Desk built as a LangGraph graph (F13): the same five agents, wired by LangGraph instead of Granite's ru |
| `workflows/refund_desk_langgraph/refund_desk_langgraph/py.typed` |  |
| `workflows/refund_desk_langgraph/tests/__init__.py` |  |
| `workflows/refund_desk_langgraph/tests/test_refund_desk_graph.py` | Refund Desk on LangGraph: same answers as the native workflow, and Granite verifies its faults by replay. |

## tests  (active (code))

| Path | Title / description |
|---|---|
| `tests/.pytest_cache/.gitignore` |  |
| `tests/.pytest_cache/CACHEDIR.TAG` |  |
| `tests/.pytest_cache/README.md` | pytest cache directory # |
| `tests/.pytest_cache/v/cache/lastfailed` |  |
| `tests/.pytest_cache/v/cache/nodeids` |  |
| `tests/.ruff_cache/.gitignore` |  |
| `tests/.ruff_cache/0.16.10/1399752670135013274` |  |
| `tests/.ruff_cache/CACHEDIR.TAG` |  |
| `tests/pyproject.toml` |  |
| `tests/README.md` | tests |
| `tests/system/__init__.py` | System-level tests (black box, over HTTP). |
| `tests/system/conftest.py` | System-test fixtures: a real Granite server in its own process, driven only through HTTP. |
| `tests/system/test_system.py` | System-level test cases: the whole product through its HTTP interface, as a user or a script would reach it. |

## scripts  (active (code))

| Path | Title / description |
|---|---|
| `scripts/.ruff_cache/.gitignore` |  |
| `scripts/.ruff_cache/0.16.10/15579513046367014733` |  |
| `scripts/.ruff_cache/0.16.10/4295180072569034657` |  |
| `scripts/.ruff_cache/0.16.10/7006256987119764914` |  |
| `scripts/.ruff_cache/CACHEDIR.TAG` |  |
| `scripts/apply_workspace_migration.py` | Apply the 2026-10-06 workspace migration. Idempotent and non-destructive. |
| `scripts/build_design_pack.py` | Build the design pack: SVG diagrams, Markdown pages, the data dictionary and one interactive HTML file. |
| `scripts/build_evidence_sheet.py` | Build the one-page assessment evidence sheet (PDF) for the FYP-1 mid evaluation. |
| `scripts/build_gsm8k_snapshot.py` | Build data/seed/gsm8k_v1: the pinned GSM8K problems the Math Crew workflow uses as its source of truth (F11). |
| `scripts/build_index.py` | Regenerate docs/workspace-index.md: one line per file (path and title), grouped by top-level folder. |
| `scripts/build_poster.py` | Build the FYP poster (22.5 x 34.5 in, portrait) from docs/poster/granite-poster.html. |
| `scripts/build_report_figures.py` | Convert the generated design diagrams (docs/diagrams/*.svg) to vector PDF for the LaTeX report. |
| `scripts/build_slides.py` | Build the FYP-1 Final slides: PowerPoint deck, self-playing SVGs, offline HTML deck and the speaker script. |
| `scripts/build_test_docs.py` | Test documentation from the tests themselves. |
| `scripts/build_truth_snapshot.py` | Build data/seed/taubench_retail_v1/ from the raw tau-bench retail data (deterministic). |
| `scripts/check_architecture.py` | Check the layer rule of the architecture by reading the imports of every source file (no code is executed). |
| `scripts/check_cassette_prompts.py` | Fail when the recorded cassette no longer matches the prompts in the code (defect D-10). |
| `scripts/check_connectors_live.py` | Exercise the connectors against real servers: send a Refund Desk run, read it back, check it, write a verdict. |
| `scripts/check_links.py` | Check that relative links in Markdown (and plain href/src in HTML) point at files that exist. |
| `scripts/check_traceability.py` | Requirements traceability: requirement (master plan) -> implementation -> tests, checked against the repositor |
| `scripts/check_workspace.py` | Check the workspace against docs/workspace-guide.md. |
| `scripts/convert_whowhen.py` | Convert the Who&When benchmark into Granite Trace v1 files and a separate label file (F10, FYP-2 study E3). |
| `scripts/design_pack/__init__.py` | Design pack: SVG design artefacts generated from the code (see scripts/build_design_pack.py). |
| `scripts/design_pack/activity.py` | Behaviour design: activity diagram with swimlanes, deployment diagram, use-case diagram. |
| `scripts/design_pack/algorithms.py` | Data structure and algorithm design: check pipeline, attribution, the VR-1 verdict rule and the replay plan. |
| `scripts/design_pack/behaviour.py` | Behaviour design: finding state machine (from the code), investigation flow, interaction overview. |
| `scripts/design_pack/components.py` | Structure design: component diagram (components, the interfaces they provide, and who uses them). |
| `scripts/design_pack/data.py` | Database design: ER diagram and data dictionary, both generated from the real tables and models. |
| `scripts/design_pack/dataflow.py` | Behaviour design: data flow diagrams (context and level 1) and the lineage graph of the Refund Desk. |
| `scripts/design_pack/domain.py` | Structure design: domain model (class diagram) and structure chart. |
| `scripts/design_pack/kit.py` | A small SVG drawing kit for the design pack: boxes, connectors, labels, and a layout lint. |
| `scripts/design_pack/pages.py` | Markdown pages of the design pack: each embeds its diagrams with the explanation the rubric asks for. |
| `scripts/design_pack/sequences.py` | Behaviour design: two sequence diagrams and a call graph computed from the source code. |
| `scripts/design_pack/structure.py` | Structure design: layer diagram, component diagram, domain model, structure chart. |
| `scripts/design_pack/viewer.py` | The interactive design pack: one self-contained HTML file (no external requests) holding every diagram. |
| `scripts/export_slides.ps1` |  |
| `scripts/export_trace_schema.py` | Write the Granite Trace v1 JSON Schema from the pydantic model (the model is the single source of truth). |
| `scripts/linkcheck-allowlist.txt` |  |
| `scripts/README.md` | scripts |
| `scripts/record_cassettes.py` | Record real model responses so the demo and the tests can run offline (Granite 'recorded mode'). |
| `scripts/record_math_crew.py` | Record real model answers for the Math Crew (F11) into data/cassettes/math_crew_v1.json. |
| `scripts/ruff.toml` |  |
| `scripts/score_usability.py` | Score a usability check (docs/manuals/usability-check-protocol.md) and print a Markdown summary. |
| `scripts/slides/__init__.py` |  |
| `scripts/slides/deck.py` | The FYP-1 Final deck, slide by slide. Numbers come from the files named in ``docs/slides/README.md``; change t |
| `scripts/slides/player.html` | __TITLE__ |
| `scripts/slides/pptx_out.py` | Render the scenes as a PowerPoint deck: native shapes, theme colours, real title placeholders, notes and a tim |
| `scripts/slides/scene.py` | Scene model for the slide deck: shapes, groups and animation steps on a 1280 x 720 canvas. |
| `scripts/slides/svg_out.py` | Render the scenes as animated SVG: one self-playing file per slide, and one offline HTML deck that presents th |
| `scripts/smoke-test.sh` |  |

## references  (read-only reference)

| Path | Title / description |
|---|---|
| `references/market/agentic-ai-market-survey-bs-fyp.docx` |  |
| `references/papers/2025_icml_whowhen.pdf` |  |
| `references/papers/2026_aaai_sdbl.pdf` |  |
| `references/papers/2026_acl-demo_protea.pdf` |  |
| `references/papers/2026_acl-findings_errorprobe.pdf` |  |
| `references/papers/2026_acl-long_agentask.pdf` |  |
| `references/papers/2026_acl-long_traceelephant.pdf` |  |
| `references/papers/2026_arxiv_dover.pdf` |  |
| `references/papers/2026_iclr_agentracer.pdf` |  |
| `references/papers/README.md` | references/papers |
| `references/README.md` | references |
| `references/templates/fyp1-mid-report-template_latex.zip` |  |
| `references/templates/fyp1-mid-report-template_rendered.pdf` |  |
| `references/university/bs-fyp-handbook-2026.pdf` |  |
| `references/university/fast-fyp-idea-selection-guide.pdf` |  |
| `references/university/fyp1-mid-assessment-guidelines-and-rubrics.pdf` |  |

## deliverables  (frozen records per stage)

| Path | Title / description |
|---|---|
| `deliverables/README.md` | deliverables |
| `deliverables/stage-0-proposal/ccp-justification/CCP_Characteristics_Not_On_Slide.md` | CCP Characteristics Not Shown on Slide 5 |
| `deliverables/stage-0-proposal/ccp-justification/generate_ccp_cheatsheet_pdf.py` | Generates Granite_CCP_Cheatsheet.pdf — a one-page, 9-card rehearsal |
| `deliverables/stage-0-proposal/ccp-justification/generate_ccp_docx.py` | Generates the Seoul Accord D.4.1 Complex Computing Problem justification |
| `deliverables/stage-0-proposal/ccp-justification/Granite_CCP_Cheatsheet.pdf` |  |
| `deliverables/stage-0-proposal/ccp-justification/Granite_CCP_Justification.docx` |  |
| `deliverables/stage-0-proposal/ccp-justification/Granite_CCP_Justification_Seoul_Accord.docx` |  |
| `deliverables/stage-0-proposal/defense-prep/CCP_and_Spikes_Full_Reasoning.md` | CCP, Spikes & Contribution — Full Panel-Defense Reasoning |
| `deliverables/stage-0-proposal/defense-prep/Full_Defense_Prep.docx` |  |
| `deliverables/stage-0-proposal/defense-prep/Full_Defense_Prep.pdf` |  |
| `deliverables/stage-0-proposal/defense-prep/Full_Defense_Speaking_Script_7to10min.md` | Full Defense Speaking Script — 7 to 10 Minutes |
| `deliverables/stage-0-proposal/defense-prep/Literature_Review_Panel_Narrative.md` | Literature Review — Workflow & Panel Narrative |
| `deliverables/stage-0-proposal/defense-prep/Slides_5_6_7_Speaking_Notes_Expanded.md` | Slides 5, 6, 7 — Expanded Speaking Notes |
| `deliverables/stage-0-proposal/design-visuals/Granite_Architecture_Atlas.html` | Granite Architecture Atlas |
| `deliverables/stage-0-proposal/design-visuals/Granite_Pipeline_Diagram.png` |  |
| `deliverables/stage-0-proposal/design-visuals/Granite_Wireframes.html` | Granite Wireframe Set |
| `deliverables/stage-0-proposal/design-visuals/Granite_Wireframes_2.html` | Granite High-Fidelity Mockups |
| `deliverables/stage-0-proposal/poc-canvas/Granite_Interactive_PoC.html` | Granite — Interactive PoC |
| `deliverables/stage-0-proposal/poc-canvas/Granite_PoC_canvas_export.html` | Granite PoC |
| `deliverables/stage-0-proposal/poc-console/.gitignore` |  |
| `deliverables/stage-0-proposal/poc-console/backend/data_loader.py` | Granite proposal-defense PoC — data loader. |
| `deliverables/stage-0-proposal/poc-console/backend/main.py` | Granite proposal-defense PoC backend. |
| `deliverables/stage-0-proposal/poc-console/backend/requirements.txt` |  |
| `deliverables/stage-0-proposal/poc-console/backend/scope_data.py` | Scope, status, and product-journey data for the Granite PoC console. |
| `deliverables/stage-0-proposal/poc-console/frontend/.gitignore` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/index.html` | Granite — Diagnosis Console |
| `deliverables/stage-0-proposal/poc-console/frontend/package-lock.json` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/package.json` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/public/onclick-demo/index.html` | Granite — Live System Demonstration |
| `deliverables/stage-0-proposal/poc-console/frontend/src/api.ts` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/App.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/EvidencePanel.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/GraphView.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/RepairReplayReport.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/RunsAggregate.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/RunsTable.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/Sidebar.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/States.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/StatTile.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/components/StatusBadge.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/main.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/pages/Evidence.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/pages/LiveDemo.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/pages/Overview.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/pages/ProductVision.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/pages/RunDetail.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/pages/RunsList.tsx` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/staticData.json` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/styles/global.css` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/types.ts` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/src/vite-env.d.ts` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/tsconfig.json` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/vite.config.static.ts` |  |
| `deliverables/stage-0-proposal/poc-console/frontend/vite.config.ts` |  |
| `deliverables/stage-0-proposal/poc-console/index.html` | Granite — Diagnosis Console |
| `deliverables/stage-0-proposal/poc-console/README.md` | Granite — Proposal-Defense PoC (Diagnosis Console) |
| `deliverables/stage-0-proposal/proposal-deck/.gitignore` |  |
| `deliverables/stage-0-proposal/proposal-deck/add_transitions_v2.js` |  |
| `deliverables/stage-0-proposal/proposal-deck/assets_console_thumb.png` |  |
| `deliverables/stage-0-proposal/proposal-deck/diagram1_cropped.png` |  |
| `deliverables/stage-0-proposal/proposal-deck/diagram4_cropped.png` |  |
| `deliverables/stage-0-proposal/proposal-deck/diagram7_cropped.png` |  |
| `deliverables/stage-0-proposal/proposal-deck/generate_proposal_deck.js` |  |
| `deliverables/stage-0-proposal/proposal-deck/generate_proposal_deck_v2.js` |  |
| `deliverables/stage-0-proposal/proposal-deck/generate_speaking_notes_pdf.py` | Generates Granite_Speaking_Notes_and_QA.pdf — a rehearsal-ready speaking-notes |
| `deliverables/stage-0-proposal/proposal-deck/Granite_Proposal_Defense.pptx` |  |
| `deliverables/stage-0-proposal/proposal-deck/Granite_Proposal_Defense_v2.pptx` |  |
| `deliverables/stage-0-proposal/proposal-deck/Granite_Speaking_Notes_and_QA.pdf` |  |
| `deliverables/stage-0-proposal/proposal-deck/Proposal_Defense_Package.md` | Granite — Proposal Defense Package (Guide §16) |
| `deliverables/stage-0-proposal/proposal-deck/Proposal_Defense_Slide_Content_Spec.md` | Granite — Proposal Defense Slide Content Specification |
| `deliverables/stage-0-proposal/proposal-documents/architecture-sketch.md` | Granite — One-Page Architecture Sketch |
| `deliverables/stage-0-proposal/proposal-documents/cost-estimate.md` | Granite — API Cost Estimate and Model Plan |
| `deliverables/stage-0-proposal/proposal-documents/diagrams/SSD1_Submit_Trace_and_Diagnose.svg` |  |
| `deliverables/stage-0-proposal/proposal-documents/diagrams/SSD2_Generate_and_Verify_Repair.svg` |  |
| `deliverables/stage-0-proposal/proposal-documents/diagrams/SSD3_Review_Diagnosis_Dashboard.svg` |  |
| `deliverables/stage-0-proposal/proposal-documents/diagrams/Use_Case_Diagram.svg` |  |
| `deliverables/stage-0-proposal/proposal-documents/FYP_Scope_CCP_and_Implementation_Plan.md` | Granite — FYP Scope, CCP Rating, and Implementation Plan |
| `deliverables/stage-0-proposal/proposal-documents/Granite_FYP_Idea_OnePage.md` | The One-Page FYP Idea Description (Official Format) |
| `deliverables/stage-0-proposal/proposal-documents/Project_Vision.md` | Granite — Project Vision |
| `deliverables/stage-0-proposal/proposal-documents/resources.md` | Granite — Resources |
| `deliverables/stage-0-proposal/proposal-documents/Software_Design_Specification.md` | Granite — Software Design Specification |
| `deliverables/stage-0-proposal/proposal-documents/Software_Development_Plan.md` | Granite — Software Development Plan |
| `deliverables/stage-0-proposal/proposal-documents/Software_Requirements_Specification.md` | Granite — Software Requirements Specification (SRS) |
| `deliverables/stage-0-proposal/proposal-documents/System_Sequence_Diagrams.md` | Granite — System Sequence Diagrams (SSDs) |
| `deliverables/stage-0-proposal/proposal-documents/Test_Plan.md` | Granite — Test Plan |
| `deliverables/stage-0-proposal/proposal-documents/Use_Case_Model.md` | Granite — Use Case Model |
| `deliverables/stage-0-proposal/README.md` | stage-0-proposal |
| `deliverables/stage-0-proposal/registration/FYP_Registration_Form_Answers.md` | Granite — FYP Registration Form Answers |
| `deliverables/stage-0-proposal/registration/Stream_Decision_Memo.docx` |  |
| `deliverables/stage-0-proposal/supervisor-briefing/generate_supervisor_pdf.py` | Generates a supervisor-shareable PDF briefing for Granite. |
| `deliverables/stage-0-proposal/supervisor-briefing/Granite_Supervisor_Briefing.pdf` |  |
| `deliverables/stage-0-proposal/supervisor-briefing/Supervisor_Briefing.md` | Supervisor Briefing — Granite |
| `deliverables/stage-1-fyp1-mid/granite_compliance-audit_fyp1-mid_v1.0.md` | Granite (F26-060): FYP-1 Mid compliance audit |
| `deliverables/stage-1-fyp1-mid/granite_design-pack_fyp1-mid_v1.0.html` | Granite design pack (FYP-1 and FYP-2) |
| `deliverables/stage-1-fyp1-mid/granite_evidence-sheet_fyp1-mid_v1.0.pdf` |  |
| `deliverables/stage-1-fyp1-mid/README.md` | Granite: FYP-1 mid evaluation deliverables (stage 1) |
| `deliverables/stage-2-fyp1-final/FYP1-FinalReport-F26-060-Granite.pdf` |  |
| `deliverables/stage-2-fyp1-final/granite_demo-video_fyp1-final_draft.mp4` |  |
| `deliverables/stage-2-fyp1-final/granite_design-pack_fyp1-final_draft.html` | Granite design pack (FYP-1 and FYP-2) |
| `deliverables/stage-2-fyp1-final/granite_poster_fyp1-final_draft.jpg` |  |
| `deliverables/stage-2-fyp1-final/granite_poster_fyp1-final_draft.pdf` |  |
| `deliverables/stage-2-fyp1-final/granite_poster_fyp1-final_v1.0.pdf` |  |
| `deliverables/stage-2-fyp1-final/granite_progress-summary_fyp1-final_draft.pdf` |  |
| `deliverables/stage-2-fyp1-final/granite_slides_fyp1-final_draft.html` | Granite: FYP-1 Final presentation (F26-060) |
| `deliverables/stage-2-fyp1-final/granite_slides_fyp1-final_draft.mp4` |  |
| `deliverables/stage-2-fyp1-final/granite_slides_fyp1-final_draft.pdf` |  |
| `deliverables/stage-2-fyp1-final/granite_slides_fyp1-final_draft.pptx` |  |
| `deliverables/stage-2-fyp1-final/README.md` | stage-2-fyp1-final |
| `deliverables/stage-3-fyp2-mid/README.md` | stage-3-fyp2-mid |
| `deliverables/stage-4-fyp2-final/README.md` | stage-4-fyp2-final |

## evidence  (append-only)

| Path | Title / description |
|---|---|
| `evidence/.gitignore` |  |
| `evidence/demos/2026-10-07_finding-accepted-review-history.jpg` |  |
| `evidence/demos/2026-10-07_finding-ranked-hypotheses.jpg` |  |
| `evidence/demos/2026-10-07_finding-refuted-experiment-and-review.jpg` |  |
| `evidence/demos/2026-10-07_new-run-form-running.jpg` |  |
| `evidence/demos/2026-10-07_run-detail-mobile-375px.jpg` |  |
| `evidence/demos/2026-10-07_run-detail-stale-price-graph.jpg` |  |
| `evidence/demos/2026-10-11_finding-confirmed-reviewed-evidence.png` |  |
| `evidence/demos/2026-10-11_guide-features-inputs-outputs.png` |  |
| `evidence/demos/2026-10-11_guide-mobile-390px.png` |  |
| `evidence/demos/2026-10-11_investigations-list-filters.png` |  |
| `evidence/demos/2026-10-11_run-detail-checks-graph.png` |  |
| `evidence/demos/2026-10-11_run-errored-unrecorded-task.png` |  |
| `evidence/demos/2026-10-13_before-poc-canvas.png` |  |
| `evidence/demos/2026-10-13_before-poc-console.png` |  |
| `evidence/demos/2026-10-13_ui-before-after.md` | UI before and after (panel action A1), 2026-10-13 |
| `evidence/demos/2026-10-13_ui-before-after.png` |  |
| `evidence/demos/2026-10-14_command-center.png` |  |
| `evidence/demos/2026-10-14_evidence-delivery-comparison.png` |  |
| `evidence/demos/2026-10-14_finding-confirmed-reviewed-evidence.png` |  |
| `evidence/demos/2026-10-14_guide-features-inputs-outputs.png` |  |
| `evidence/demos/2026-10-14_guide-features-vr1-explorer.png` |  |
| `evidence/demos/2026-10-14_investigations-list-filters.png` |  |
| `evidence/demos/2026-10-14_new-run-form.png` |  |
| `evidence/demos/2026-10-14_pipeline-trace-phone-390px.png` |  |
| `evidence/demos/2026-10-14_pipeline-trace-silent-failure.png` |  |
| `evidence/demos/2026-10-14_run-detail-checks-graph.png` |  |
| `evidence/demos/2026-10-14_run-errored-unrecorded-task.png` |  |
| `evidence/demos/2026-10-14_step-inspector-order-lookup.png` |  |
| `evidence/demos/2026-10-14_task-studio-scenarios.png` |  |
| `evidence/demos/2026-10-14_verification-lab-accepted.png` |  |
| `evidence/demos/2026-10-14_verification-lab-light-theme.png` |  |
| `evidence/demos/2026-10-14_verification-lab-phone-390px.png` |  |
| `evidence/demos/2026-10-14_workbench-redesign.md` | Interface redesign into an investigation workbench, 2026-10-14 |
| `evidence/demos/2026-11-15_connections-phoenix.png` |  |
| `evidence/demos/2026-11-15_evaluation-benchmark-v0.png` |  |
| `evidence/demos/2026-11-15_evaluation-phone-390px.png` |  |
| `evidence/demos/2026-11-15_fault-lab-batch.png` |  |
| `evidence/demos/2026-11-15_finding-investigate-confirmed.png` |  |
| `evidence/demos/2026-11-15_imported-finding-verdict-sent.png` |  |
| `evidence/demos/2026-11-15_phoenix-live-check.json` |  |
| `evidence/demos/2026-11-15_phoenix-verdict-annotation.png` |  |
| `evidence/demos/2026-11-15_ui-case-file-dark.png` |  |
| `evidence/demos/2026-11-15_ui-case-file-rail.png` |  |
| `evidence/demos/2026-11-15_ui-inbox-phone-390px.png` |  |
| `evidence/demos/2026-11-15_ui-inbox.png` |  |
| `evidence/demos/2026-11-15_ui-run-checks-tab.png` |  |
| `evidence/demos/2026-11-15_ui-run-trace-tab.png` |  |
| `evidence/demos/2026-11-15_ui-style-guide.png` |  |
| `evidence/demos/2026-11-25_langfuse-live-check.json` |  |
| `evidence/demos/2026-12-05_check-editor.png` |  |
| `evidence/demos/2026-12-05_fault-lab-math-crew.png` |  |
| `evidence/demos/2026-12-05_import-whowhen.png` |  |
| `evidence/demos/2026-12-05_math-crew-case-confirmed.png` |  |
| `evidence/demos/2026-12-05_math-crew-new-run.png` |  |
| `evidence/demos/2026-12-05_recovered-run.png` |  |
| `evidence/demos/2026-12-05_whowhen-finding.png` |  |
| `evidence/README.md` | evidence |
| `evidence/repo/2026-10-09_ci-run-37924480165.md` | CI run 37924480165 (GitHub Actions), 2026-10-09 |
| `evidence/repo/2026-10-11_render-app-home.png` |  |
| `evidence/repo/2026-10-11_render-deployment.md` | First public deployment on Render, 2026-10-11 |
| `evidence/repo/2026-10-11_render-service-live.png` |  |
| `evidence/repo/2026-10-11_render-smoke-test.png` |  |
| `evidence/repo/2026-10-11_repository-evidence.md` | Repository evidence, 2026-10-11 |
| `evidence/reports/2026-10-07_accessibility-audit.md` | Accessibility audit, 2026-10-07 |
| `evidence/reports/2026-10-11_test-results.md` | Test results, 2026-10-11 |
| `evidence/uat/2026-12-05_usability-check-results.csv` |  |
| `evidence/uat/2026-12-05_usability-check-summary.md` | Usability check summary |
| `evidence/uat/2026-12-05_usability-test-tool.html` | GRANITE Usability Test |

## archive  (history)

| Path | Title / description |
|---|---|
| `archive/migration-map_2026-10-06.tsv` |  |
| `archive/pre-granite/TraceCause_AgentTestLab_Pitch.md` | Granite / Agent Autopsy 2.0 / AgentTestLab — Pasted Pitch |
| `archive/pre-granite/TraceCause_Product_Vision_UI.md` | Granite — Full Product Vision ("Mission Control Center" UI) |
| `archive/proposal-phase/audits/01_Executive_Audit_and_Verdict.md` | Granite — Independent Critical Audit and Verdict |
| `archive/proposal-phase/audits/02_Panel_Defense_Question_Bank.md` | Granite — Adversarial Rejection Attempt + Panel Defense Bank |
| `archive/proposal-phase/audits/03_Proposal_Slides_with_Speaker_Notes.md` | Granite — Proposal Defense Deck (10 slides, guide §16 order) |
| `archive/proposal-phase/audits/04_Granite_Knowledge_Base.md` | Granite — Layman-to-Expert Knowledge Base |
| `archive/proposal-phase/audits/05_Repository_Change_and_Commit_Plan.md` | Granite — Repository Change and Commit Plan |
| `archive/proposal-phase/audits/06_Expanded_Scope_and_Feasibility_Plan.md` | Granite — Expanded Scope and Feasibility Plan |
| `archive/proposal-phase/audits/07_Handbook_2026_Compliance_Audit_and_Response.md` | Granite — Handbook (2026, 3rd Edition DRAFT) Compliance Audit & Strategic Response |
| `archive/proposal-phase/explanations/explanation.md` | Complete FYP Guide & Architectural Reconstitution: Project Granite |
| `archive/proposal-phase/explanations/Granite_Full_Project_Explanation.md` | Granite — Full Project Explanation |
| `archive/proposal-phase/tracking/Guide_Compliance_Audit.md` | Granite — Full Sub-Part Compliance Audit vs. FAST FYP Guide (all 30 pages, all 17 sections + Annex A/C) |
| `archive/proposal-phase/tracking/markdowns-index_pre-reorg.md` | Granite — Documentation Index |
| `archive/proposal-phase/tracking/Pre_Defense_Checklist.md` | Pre-Defense Checklist — Compiled from AI_Usage_Log.md |
| `archive/proposal-phase/tracking/Team_Action_Items.md` | Team Action Items — Human-Only, Before Defense |
| `archive/proposal-phase/tracking/Traceability_Matrix.md` | Granite — Traceability Matrix & Final Consistency Audit |
| `archive/README.md` | archive |
| `archive/reference-materials/fyp-poster-f26-060-granite-original.pdf` |  |
| `archive/reference-materials/fyp-poster-redesigned-preview.pdf` |  |
| `archive/reference-materials/whatsapp-image-salon360-reference.jpeg` |  |
| `archive/superseded/AgenTracer_vs_WhoWhen_Analysis.md` | Who&When vs. AgenTracer — Overlap, Novelty, and FYP Feasibility Analysis |
| `archive/superseded/bs-fyp-handbook-2026-draft_superseded-2026-11-11.pdf` |  |
| `archive/superseded/export-diagrams_v1.0_2026-10-11.py` | Generate the diagrams that must always match the code, as Mermaid inside Markdown files. |
| `archive/superseded/master-plan_v1.0_2026-10-04.md` | Granite — FYP Master Execution Plan |

## .claude  (tool configuration)

| Path | Title / description |
|---|---|
| `.claude/launch.json` |  |

## .github  ()

| Path | Title / description |
|---|---|
| `.github/CONTRIBUTING.md` | How we change this repository |
| `.github/pull_request_template.md` | ## What changed and why |
| `.github/workflows/cd.yml` |  |
| `.github/workflows/ci.yml` |  |

## .ruff_cache  ()

| Path | Title / description |
|---|---|
| `.ruff_cache/.gitignore` |  |
| `.ruff_cache/0.16.10/100586391094123807` |  |
| `.ruff_cache/0.16.10/10589972521745352778` |  |
| `.ruff_cache/0.16.10/14343649000513721823` |  |
| `.ruff_cache/0.16.10/14636582140176922405` |  |
| `.ruff_cache/0.16.10/1485019838327792367` |  |
| `.ruff_cache/0.16.10/15211682172464530225` |  |
| `.ruff_cache/0.16.10/1540150935320825103` |  |
| `.ruff_cache/0.16.10/3778949818342209485` |  |
| `.ruff_cache/0.16.10/4460093553141118029` |  |
| `.ruff_cache/0.16.10/5562363889923278664` |  |
| `.ruff_cache/CACHEDIR.TAG` |  |
