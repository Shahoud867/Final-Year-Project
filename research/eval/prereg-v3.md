# Pre-registration v3: benchmark v1 on Refund Desk (re-execution test, verification as a trust label, a stronger judge)

Written 2026-12-01, before any run of `research/eval/benchmark_v1.py` and before the re-execution test existed in code.
The harness stores the SHA-256 of this file with its results; a changed file means a new version and a new run. Commit
this file before quoting any result from it.

Written by the AI assistant at the request of Shahoud Shahid (AI usage log, thirty-second session). The team has not yet
reviewed it.

## Why a v1

Benchmark v0 ([results](results/2026-11-15_benchmark-v0.md), [notes](results/2026-11-15_benchmark-v0-notes.md)) found
that verification never raised top-1 accuracy above the ranking: interventions come from failed checks (ADR-011), so
when the origin's own check is removed there is no corrected value to test and the origin is skipped. All 25 ranking
misses were `stale_price` runs with CT-LOOKUP removed, and in every one the true origin was ranked second to fourth and
skipped.

**Already seen before this file was written (exploratory, not pre-registered):** a re-reading of the v0 results on
2026-12-01 showed that no investigation confirmed a step other than the true origin. Confirmations were right 28/28 at
100% coverage, 55/55 at 60% and 38/38 at 40%, and every ranking miss was left unconfirmed. This motivated RQ5; it is
reported as exploratory wherever it is quoted.

## Questions

| ID | Question |
|---|---|
| RQ3 | When no kept check names the correct value of a suspect, can a re-execution test (run the suspect again, fresh, against controls that keep its recorded output) let Investigate confirm the true origin, so that verified top-1 rises above the ranking at reduced coverage? |
| RQ4 | Does the re-execution test confirm innocent steps? |
| RQ5 | Is a confirmed verdict a reliable trust label? Precision (confirmed answers that are the true origin) and coverage (runs with a confirmed answer), for patch-only verification and for patch-or-re-execution |
| RQ6 | Does a larger open model used as a judge do better than the 3B judge of v0, and better than Granite's ranking when both see the same partial checks? |

## The re-execution test (defined here, implemented after this file)

For a suspect step X of a run Granite executed:

- **Intervention arm (N replays):** steps before X are reused as recorded; X and every later step run again.
- **Control arm (M replays):** steps up to and including X are reused as recorded; the later steps run again.
- Both arms use the same seeds as a patch experiment (base seed 1000; interventions 1000+i, controls 1500+j).
- **Verdict, rule VR-1/RX:** CONFIRMED with the VR-1 thresholds (at least 80% of the intervention replays correct,
  at most 20% of the controls correct). A low pass rate is **INCONCLUSIVE, never REFUTED**: a fault that repeats on
  every run (a persistent bug) also survives a re-run, so the test cannot clear a step.
- **Used only as a fallback:** Investigate uses a patch derived from a failed kept check when one exists, and the
  re-execution test only when none does. Imported traces are never re-executed.

The faults of this study are injected into the observed run only and are not injected again when a step is re-run.
The re-execution test therefore models a transient fault (a stale read, a sampling error, a damaged hand-off). That is
a property of the test, and it is stated wherever a result is quoted.

## Fixed setup

- **System, population, conditions, seeds:** exactly as v0 (prereg v2): Refund Desk, `llama3.2:3b` through local
  Ollama, the 10 delivered-order example tasks, conditions clean, `stale_price` (s2), `dropped_item` (s1),
  `handoff_drift` (s4), run seed 1, N = 5, M = 2, base seed 1000, budget 21 replays, the same coverage levels (100%,
  60%, 40%) and the same seeded subsets. The 40 original runs are served from the saved cassette, so they are the v0
  runs byte for byte; only the new replays call the model, and their answers are saved to the same cassette.
- **Ground truth:** the fault's target step, read only by the scoring code.

## Methods (top-1 step on detected faulty runs, every coverage level and subset)

| Method | Answer |
|---|---|
| `last_agent`, `earliest_check`, `granite_rank` | as in v0 |
| `granite_verified` | as in v0: confirmed step with patch-only verification, else the ranking's answer |
| `granite_verified_rx` | confirmed step with patch-or-re-execution verification, else the ranking's answer |

Two extra experiments on every detected faulty run, at 100% coverage:

- **Origin re-execution:** a re-execution test on the true origin, even though a patch exists (how often does the test
  confirm a real origin?).
- **Upstream re-execution:** a re-execution test on the step the origin reads from, when there is one (s1 for
  `stale_price`, s3 for `handoff_drift`; none for `dropped_item`). An innocent step whose re-run also re-runs the origin;
  it should not be confirmed.

**Judge (RQ6):** `qwen2.5:7b` (Apache-2.0) through the same Ollama, temperature 0, seed 1, the v0 judge prompt:
(a) the trace only, as in v0; (b) the trace plus the results of the checks kept in draw 0 of the 40% level, compared
with `granite_rank` on the same cells.

## Expectations, stated before the run

Predictions, not pass thresholds. Every one is reported whether it holds or not.

| ID | Prediction |
|---|---|
| E6 | At 40% coverage, `granite_verified_rx` is at least 85% and above `granite_rank` (82% in v0); at 60% it is above 90% |
| E7 | No investigation confirms a step other than the true origin, with either kind of verification (precision of confirmed answers at least 95% at every level) |
| E8 | The upstream re-execution test confirms none of the innocent steps (0 of about 20) |
| E9 | The origin re-execution test confirms at least 80% of true origins |
| E10 | Coverage of confirmed answers rises with re-execution at 60% and 40% (more runs end with a confirmed answer), at the cost of more replays per investigation |
| E11 | The 7B judge on the trace only beats the 3B judge (10/30) but stays below `granite_rank` at 100% coverage; with the 40% draw-0 checks it stays below `granite_rank` on the same cells |

## Reporting

Counts and Wilson 95% intervals for every metric, the per-run table, every deviation, and the cost (replays and model
calls). Infrastructure failures may be re-run and are listed. Results carry the git commit, a dirty-tree flag, the
SHA-256 of this file and of the source files.

## Not claimed

Anything beyond this workflow, these three injected faults and this model. The re-execution test cannot confirm a
fault that repeats when the step is re-run, and its confirmations here depend on the faults not being re-injected.
The judge comparison uses one open 7B model on a laptop CPU, not a frontier model.
