# Benchmark v2, 2026-12-05: how to read the results

Protocol: [`prereg-v4.md`](../prereg-v4.md), SHA-256 `ab8dd5222eead5e8…` (stored in both results files). Runs:
[run 1](2026-12-05_benchmark-v2-run1.md) and [run 2](2026-12-05_benchmark-v2-run2.md), with every row in the JSON
beside each.

Written by the AI assistant that built the workflows and ran the study (AI usage log, thirty-fourth session). Not yet
reviewed by the team.

## What was run

128 runs, all from recorded answers of `llama3.2:3b` (no new model calls during the study): Refund Desk on Granite's
runner (A, 40), Refund Desk on LangGraph (B, 40) and Math Crew (C, 48: 12 GSM8K problems, clean and three faults),
every check kept, Investigate on every finding with N = 5, M = 2 and a budget of 21 replays. 32 runs are clean (25%).
This meets the original FYP-1 target of master plan section 31 (at least 120 runs, 20% clean, two workflows, two
runtimes).

## Run 1 found a bug; run 2 is after the fix

Run 1 broke prediction E12: B detected 21 of 30 faulty runs against 30 of 30 for A, and A and B agreed on 30 of 40
runs. All ten differences were `handoff_drift` runs. The LangGraph adapter rebuilt each node's input from the graph
state and so ignored a value damaged in transit (an input-stage fault): the fault was never applied. The adapter now
gives the node what the runner resolved (`granite_sdk/langgraph.py`, with a test), and run 2 repeated the study
unchanged otherwise. **Run 2 is a post-hoc repeat after a fix the study itself found;** run 1 is kept and quoted.

## Results against the predictions

| Id | Prediction | Run 1 | Run 2 | Held? |
|---|---|---|---|---|
| E12 | B equals A run for run (final output, detection, top-1, verdict), 40/40 | 30/40 | 40/40 | **No in run 1** (adapter bug); yes after the fix |
| E13 | At least 90% of completed faulty Math Crew runs open a finding | 33/35 | 33/35 (94%) | Yes |
| E14 | Where the clean run passed, the ranking names the planted step first, at least 80% | 3/3 | 3/3 | Yes, on one problem only |
| E15 | No confirmation of a wrong step (A, B; C where the clean run passed) | 0 wrong | 0 wrong (28/28, 28/28, 3/3) | Yes |
| E16 | Natural Math Crew failures (exploratory) | see below | see below | No prediction |

## What the Math Crew shows, and what it does not

1. **The model fails most of these problems on its own.** 11 of 12 clean runs were flagged: `llama3.2:3b` got the
   wrong answer to 11 of 12 short GSM8K problems. These are failures nobody planted, which is the kind FYP-2 needs; but
   only one problem (gsm8k-test-0003) was answered correctly, so E14 rests on three runs.
2. **On natural failures the ranking blames the Planner** (10 of 11), which is where a word problem is usually
   misread. There is no label to score this against. Investigate confirmed a step in 1 of the 11 (the Writer, on
   gsm8k-test-0001) and ran out of its budget on the others; for 9 of them some replays had no recorded answer (the
   replays of only two natural failures were recorded live), so those were not real tests.
3. **Faults planted on top of a natural mistake have two causes.** On problems the model already got wrong, a planted
   `handoff_drift` was ranked first only 2 of 12 times: the Planner's own mistake came first. That is not a ranking
   error, and it is why the protocol scores only problems whose clean run passed.
4. **Two faulty runs were not detected** (`wrong_operator` on gsm8k-test-0001, `handoff_drift` on gsm8k-test-0004):
   the planted change did not make the final answer wrong compared with the clean run's own wrong answer, or happened
   to cancel out. One `wrong_operator` run ended as errored (division by zero).

## What the numbers do not support

- **Refund Desk A repeats v0 and v1** (same tasks, faults and recording); it is a check that nothing broke, not new
  evidence. B shows that the LangGraph adapter reproduces it, not that Granite works on LangGraph workflows in general.
- **The faults and checks are still ours** for every planted fault; only the natural Math Crew failures are not.
- **One small model, one prompt version, short problems.** Intervals are wide; the C* row has n = 3.
- **Recorded mode only:** a replay whose answer was never recorded counts as an error. 110 Math Crew replays had none.

## Run 3: re-run after the ranking change (5 December 2026, not a new study)

The NFR-01 measurement found that on a 50-step chain the distance decay let unchecked steps near the symptom outrank a
failed step check far upstream. `attribution.py` now gives direct evidence a floor just above the best score an
unchecked step can get. The floor only takes effect beyond nine steps of distance, and no benchmark workflow is that long
(unit test TC-ATT-08 checks the scores are unchanged up to distance nine). To show it, benchmark v2 was run again in
recorded mode with the changed code: `2026-12-05_benchmark-v2-run3.json` has the same 128 rows and the same metrics as
run 2, field for field.

The source hashes in run 3 differ from run 2 for three reasons, none of which changes a result: `attribution.py`
contains the change; this checkout stores files with Windows line endings (with line endings normalised, the other
source files and the Math Crew recording match run 2); and the Refund Desk recording gained the answers recorded for the
fix-suggestion demonstration after run 2 (additions only, recorded in the AI usage log).
