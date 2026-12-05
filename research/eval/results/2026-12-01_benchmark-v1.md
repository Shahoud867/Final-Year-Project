# Benchmark v1, Refund Desk (2026-12-01)

Protocol: `research/eval/prereg-v3.md` (SHA-256 `5a5be44bcaaf3a03`). Models llama3.2:3b (workflow) and qwen2.5:7b (judge). HEAD `7a9accef12`, working tree dirty: True (source files are pinned by SHA-256 in the JSON). Mode: live.

| Metric | Result |
|---|---|
| Runs completed | 40/40 (100%, 91%-100%) |
| Faulty runs detected | 30/30 (100%, 89%-100%) |
| Clean runs with a finding | 1/10 (10%, 2%-40%) |

## Top-1 attribution by step-check coverage

| Method | 100% | 60% | 40% |
|---|---|---|---|
| last_agent | 0/30 (0%, 0%-11%) | 0/90 (0%, 0%-4%) | 0/90 (0%, 0%-4%) |
| earliest_check | 30/30 (100%, 89%-100%) | 58/90 (64%, 54%-74%) | 40/90 (44%, 35%-55%) |
| granite_rank | 30/30 (100%, 89%-100%) | 81/90 (90%, 82%-95%) | 74/90 (82%, 73%-89%) |
| granite_verified | 30/30 (100%, 89%-100%) | 81/90 (90%, 82%-95%) | 74/90 (82%, 73%-89%) |
| granite_verified_rx | 30/30 (100%, 89%-100%) | 89/90 (99%, 94%-100%) | 86/90 (96%, 89%-98%) |

## Verification as a trust label

| Level | Verification | Precision of confirmed answers | Runs with a confirmed answer | Wrong confirmations | Mean replays per investigation |
|---|---|---|---|---|---|
| 100% | patch only (v0) | 28/28 (100%, 88%-100%) | 28/30 (93%, 79%-98%) | 0 | 7.0 |
| 100% | patch or re-execution | 28/28 (100%, 88%-100%) | 28/30 (93%, 79%-98%) | 0 | 7.93 |
| 60% | patch only (v0) | 55/55 (100%, 94%-100%) | 55/90 (61%, 51%-70%) | 0 | 4.67 |
| 60% | patch or re-execution | 83/83 (100%, 96%-100%) | 83/90 (92%, 85%-96%) | 0 | 8.87 |
| 40% | patch only (v0) | 38/38 (100%, 91%-100%) | 38/90 (42%, 32%-52%) | 0 | 3.27 |
| 40% | patch or re-execution | 80/80 (100%, 95%-100%) | 80/90 (89%, 81%-94%) | 0 | 10.34 |

## Re-execution tests at 100% coverage

| Test | Confirmed |
|---|---|
| On the true origin | 27/30 (90%, 74%-96%) |
| On the true origin, stale_price | 9/10 (90%, 60%-98%) |
| On the true origin, dropped_item | 9/10 (90%, 60%-98%) |
| On the true origin, handoff_drift | 9/10 (90%, 60%-98%) |
| On the innocent step the origin reads from (should be 0) | 0/20 (0%, 0%-16%) |
| Upstream verdicts | {'confirmed': 0, 'inconclusive': 20, 'error': 0} |

## Judges

| Judge | Top-1 |
|---|---|
| llama3.2:3b, trace only (v0 recording) | 10/30 (33%, 19%-51%) |
| qwen2.5:7b, trace only | 0/30 (0%, 0%-11%) |
| qwen2.5:7b, trace plus the 40% draw-0 checks | 12/30 (40%, 25%-58%) |
| granite_rank on the same 40% draw-0 cells | 24/30 (80%, 63%-90%) |

## Per run

| Order | Fault | Detected | Origin | Rank (40%, d0) | Verified rx (40%, d0) | Origin rx | Upstream rx | 7B judge |
|---|---|---|---|---|---|---|---|---|
| #W1023987 | none | False |  |  |  |  |  |  |
| #W1023987 | stale_price | True | s2 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1023987 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1023987 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1052399 | none | False |  |  |  |  |  |  |
| #W1052399 | stale_price | True | s2 | s1 | s2 | confirmed | inconclusive | s3 |
| #W1052399 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1052399 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1067251 | none | False |  |  |  |  |  |  |
| #W1067251 | stale_price | True | s2 | s2 | s2 | confirmed | inconclusive | s3 |
| #W1067251 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1067251 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | None |
| #W1166549 | none | False |  |  |  |  |  |  |
| #W1166549 | stale_price | True | s2 | s3 | s2 | confirmed | inconclusive | s3 |
| #W1166549 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1166549 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1326557 | none | False |  |  |  |  |  |  |
| #W1326557 | stale_price | True | s2 | s3 | s3 | inconclusive | inconclusive | s3 |
| #W1326557 | dropped_item | True | s1 | s1 | s1 | inconclusive |  | s3 |
| #W1326557 | handoff_drift | True | s4 | s4 | s4 | inconclusive | inconclusive | s3 |
| #W1335809 | none | True |  |  |  |  |  |  |
| #W1335809 | stale_price | True | s2 | s2 | s2 | confirmed | inconclusive | s3 |
| #W1335809 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1335809 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1341845 | none | False |  |  |  |  |  |  |
| #W1341845 | stale_price | True | s2 | s1 | s2 | confirmed | inconclusive | s3 |
| #W1341845 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1341845 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1504875 | none | False |  |  |  |  |  |  |
| #W1504875 | stale_price | True | s2 | s2 | s2 | confirmed | inconclusive | s3 |
| #W1504875 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1504875 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1519594 | none | False |  |  |  |  |  |  |
| #W1519594 | stale_price | True | s2 | s1 | s2 | confirmed | inconclusive | s3 |
| #W1519594 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1519594 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
| #W1523776 | none | False |  |  |  |  |  |  |
| #W1523776 | stale_price | True | s2 | s2 | s2 | confirmed | inconclusive | s3 |
| #W1523776 | dropped_item | True | s1 | s1 | s1 | confirmed |  | s3 |
| #W1523776 | handoff_drift | True | s4 | s4 | s4 | confirmed | inconclusive | s3 |
