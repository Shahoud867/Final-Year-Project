# Benchmark v1, 2026-12-01: how to read the results

Protocol: [`prereg-v3.md`](../prereg-v3.md), SHA-256 `5a5be44bcaaf3a03…` (stored in the results file). Numbers:
[`2026-12-01_benchmark-v1.md`](2026-12-01_benchmark-v1.md) and the full per-run record in the JSON beside it.

Written by the AI assistant that designed and ran the study (AI usage log, thirty-second session). Not yet reviewed by
the team.

## What was run

The 40 runs of benchmark v0 (10 tasks, clean and three faults), served byte for byte from the saved recording, with new
live replays on `llama3.2:3b` for the re-execution test, then `qwen2.5:7b` as a judge on the 30 faulty runs, once with
the trace only and once with the checks kept in draw 0 of the 40% level. One laptop CPU, 1 and 2 December 2026.

## Results against the predictions

| ID | Prediction | Result | Held? |
|---|---|---|---|
| E6 | With re-execution, at least 85% at 40% coverage and above the ranking; above 90% at 60% | 86/90 (96%) against 74/90 (82%); 89/90 (99%) | Yes |
| E7 | No investigation confirms a wrong step; precision at least 95% at every level | 0 wrong; 28/28, 83/83 and 80/80 | Yes |
| E8 | The upstream re-execution test confirms no innocent step | 0/20 | Yes |
| E9 | The origin re-execution test confirms at least 80% | 27/30 (90%) | Yes |
| E10 | More runs end confirmed at 60% and 40%, at a higher replay cost | 61% to 92% and 42% to 89%; 4.7 to 8.9 and 3.3 to 10.3 replays | Yes |
| E11 | The 7B judge on the trace beats the 3B judge (10/30), stays below the ranking, and with the kept checks stays below the ranking on the same cells | 0/30 against 10/30; with checks 12/30 against 24/30 | **In part.** The first half was wrong: the larger judge did worse |

## Why the 7B judge scored zero

Its answers were read one by one. On the trace alone it blamed the Policy step (s3) in all 30 runs; one answer was written
`"3"`, which the parser counts as no answer and which would have been wrong anyway. No fault in this study is injected at
s3. Prompts were 700 to 1,150 tokens, well inside the 4,096-token window, so nothing was cut off. The 3B judge's 10/30
also comes from a habit: it blamed s4 in 21 of 30 runs, and s4 is the origin of every handoff-drift run, which are its
only right answers.

## What the numbers do not support

1. **191 confirmations are not 191 independent failures.** They are check subsets of the same 30 faulty runs. The
   Wilson intervals treat the cases as independent and are too narrow at 60% and 40%.
2. **v1 does not replicate v0.** Detection and ranking use the same 40 runs.
3. **The re-execution test was only tried on transient faults.** The faults are injected into the observed run only, so
   a re-run is free of them by construction. A bug that repeats would end INCONCLUSIVE.
4. **The judge result covers two small open models, one prompt and three fault positions.** It says nothing about
   frontier models.
5. **Task #W1326557** gave no confirmation for any of its three faults: both arms failed in every replay. The cause was
   not investigated.

## Deviations and reproducibility

- The working tree was not committed when the study ran (`git_dirty` is true). The source files and the protocol are
  pinned by SHA-256 in the results file; the protocol was not committed to git before the run.
- While the judge phase was running, the metrics code of `benchmark_v1.py` gained detection by fault, and the lines of
  `verification.py` were re-wrapped for lint. The metrics were recomputed from the stored rows afterwards by
  `summarize_v1.py`; the rows were not changed.
