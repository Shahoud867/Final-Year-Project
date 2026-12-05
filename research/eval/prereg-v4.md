# Pre-registration v4: benchmark v2 (two workflows, two runtimes, at least 120 runs)

Written 2026-12-05, before `research/eval/benchmark_v2.py` existed and before any run of it. The harness stores the
SHA-256 of this file with its results; a changed file means a new version and a new run. Commit this file before
quoting any result from it.

Written by the AI assistant at the request of Shahoud Shahid (AI usage log, thirty-fourth session). The team has not
yet reviewed it.

## Why

The master plan's FYP-1 target (section 31, before change C-05) asked for a benchmark v0 of at least 120 runs, at
least 20% clean, on two workflows and two runtimes. Benchmarks v0 and v1 used 40 runs of one workflow on one runtime.
This study meets the original target with the second workflow (Math Crew, F11) and the LangGraph adapter (F13). It
does not repeat the coverage ablation of v1.

**Corrected before any run (2026-12-05):** population C was first written as 20 problems; the workflow offers 12 example problems and only those were recorded, so C is 48 runs and the study 128 runs. Nothing had been run against this file when it was changed.

**Already seen before this file was written (not pre-registered):** while recording the Math Crew answers, 10 of the
first 11 clean Math Crew runs opened a finding, i.e. `llama3.2:3b` gets most of these GSM8K problems wrong on its own,
and one `wrong_operator` run ended as errored (division by zero). Statements about natural Math Crew failures below
are therefore exploratory.

## Populations

| Id | System | Runtime | Tasks | Conditions | Runs |
|---|---|---|---|---|---|
| A | Refund Desk | Granite runner | the 10 delivered-order examples (as v0, v1) | clean, `stale_price` s2, `dropped_item` s1, `handoff_drift` s4 | 40 |
| B | Refund Desk on LangGraph | clean runs: executed by LangGraph itself (`run_with_langgraph`); faulty runs: the graph's nodes executed by Granite's runner, because LangGraph has no fault-injection hook | same | same | 40 |
| C | Math Crew | Granite runner | the 12 example GSM8K problems recorded on 2026-12-05 (`data/cassettes/math_crew_v1.json`) | clean, `wrong_operator` s2, `calculator_drift` s3, `handoff_drift` s4 | 48 |

128 runs, 32 clean (25%). Model `llama3.2:3b`, run seed 1, recorded answers only (no new model calls), every check of
each workflow kept (100% coverage). Investigate with N = 5, M = 2, budget 21, in recorded mode; a replay whose answer
was never recorded ends as an error and is reported, not retried live.

## Questions and predictions

| Id | Question | Prediction (fixed now) |
|---|---|---|
| E12 | Does the LangGraph runtime change anything? | Population B gives the same final outputs, the same detection, the same top-1 step and the same verdicts as A, run for run (40/40) |
| E13 | Are planted Math Crew faults detected? | At least 90% of completed faulty runs open a finding |
| E14 | Where the clean run of the same problem passed every check (no natural error), does the ranking name the planted step first? | At least 80% of those detected faulty runs |
| E15 | Are confirmations still never wrong? | No investigation in A or B confirms a step other than the injected one; in C, among runs whose clean counterpart passed, none confirms a step other than the injected one |
| E16 | Natural Math Crew failures (exploratory, no prediction) | Report how many clean runs are flagged, which step the ranking blames, and what Investigate concludes; there is no ground truth for these |

A faulty Math Crew run whose clean counterpart already failed has two causes (the model's own mistake and the planted
fault); its top-1 is reported separately and is not scored against the planted step.

## Metrics and reporting

Counts with Wilson 95% intervals; detection, flags on clean runs, top-1 of the ranking and of the earliest failing step
check (baseline), investigations confirmed, confirmed-and-right, replays used, replays that could not run because no
answer was recorded. Every number in the report traces to the results JSON, which stores the SHA-256 of this file and
of the source files the harness imports. Ties and losses are reported.
