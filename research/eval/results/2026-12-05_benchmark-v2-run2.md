# Benchmark v2 (2026-12-05)

Protocol: `research/eval/prereg-v4.md` (SHA-256 `ab8dd5222eead5e8`). Recorded answers of llama3.2:3b only; every check kept; Investigate with N = 5, M = 2, budget 21.

| Population | Runs | Completed | Clean runs flagged | Faulty runs detected | Top-1 = planted step | Earliest failing check = planted step | Confirmed | Confirmed and right | Replays without a recorded answer |
|---|---|---|---|---|---|---|---|---|---|
| A Refund Desk, Granite runner | 40 | 40 | 1/10 (10%, 2%-40%) | 30/30 (100%, 89%-100%) | 30/30 (100%, 89%-100%) | 30/30 (100%, 89%-100%) | 28 | 28/28 (100%, 88%-100%) | 2 |
| B Refund Desk, LangGraph | 40 | 40 | 1/10 (10%, 2%-40%) | 30/30 (100%, 89%-100%) | 30/30 (100%, 89%-100%) | 30/30 (100%, 89%-100%) | 28 | 28/28 (100%, 88%-100%) | 1 |
| C Math Crew (all) | 48 | 47 | 11/12 (92%, 65%-99%) | 34/36 (94%, 82%-98%) | 24/34 (71%, 54%-83%) | 14/34 (41%, 26%-58%) | 4 | 4/4 (100%, 51%-100%) | 110 |
| C Math Crew, problems whose clean run passed | 4 | 4 | 0/1 (0%, 0%-79%) | 3/3 (100%, 44%-100%) | 3/3 (100%, 44%-100%) | 3/3 (100%, 44%-100%) | 3 | 3/3 (100%, 44%-100%) | 0 |

E12, A and B identical run for run (final output, finding, top-1, confirmed step): 40/40

## Natural Math Crew failures (clean runs, exploratory)

| Problem | Status | Finding | Top-1 | Confirmed |
|---|---|---|---|---|
| gsm8k-test-0000 | completed | yes | s4 |  |
| gsm8k-test-0001 | completed | yes | s2 | s4 |
| gsm8k-test-0003 | completed | no |  |  |
| gsm8k-test-0004 | completed | yes | s2 |  |
| gsm8k-test-0006 | completed | yes | s2 |  |
| gsm8k-test-0013 | completed | yes | s2 |  |
| gsm8k-test-0015 | completed | yes | s2 |  |
| gsm8k-test-0018 | completed | yes | s2 |  |
| gsm8k-test-0021 | completed | yes | s2 |  |
| gsm8k-test-0022 | completed | yes | s2 |  |
| gsm8k-test-0023 | completed | yes | s2 |  |
| gsm8k-test-0024 | completed | yes | s2 |  |
