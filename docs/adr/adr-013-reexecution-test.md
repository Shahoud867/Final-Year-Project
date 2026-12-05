# ADR-013: Test a suspect with no corrected value by running it again (re-execution test, rule VR-1/RX)

| | |
|---|---|
| Status | proposed (implemented on branch `feat/fyp1-final-delivery`, 2026-12-01) |
| Date | 2026-12-01 |
| Owner | to be assigned by the team (verification is Saif's area in the master plan) |
| Reviewers | two other members, to be assigned |
| Related | `granite_core/verification.py` (`reexecution_test`, `decide`, `summarize`), `runner.py` (`execute_replay`), `experiment.py` (`plan_intervention`), `apps/api/granite_api/services/experiments.py` (`can_reexecute`), ADR-006, ADR-011, change C-08, pre-registration v3 |

## Context

Since ADR-011 a replay patches the suspect step with the value its failed check expects. A step that has no failed check (or no check at all) therefore cannot be tested: Investigate skips it. Benchmark v0 showed the cost. With the origin's own check removed, the ranking put the true origin second to fourth in 25 runs, and every one of those runs ended unverified because the origin was skipped. Verification never raised accuracy above the ranking (E4 in the v0 notes).

A real team will not write a check for every step, so this gap is the normal case, not an edge case.

## Decision

When no failed check and no repair rule says what a suspect's output should be, and Granite executed the run itself, test the suspect by re-executing it:

- **Intervention arm (N replays):** steps before the suspect are reused as recorded; the suspect and every later step run again.
- **Control arm (M replays):** steps up to and including the suspect are reused as recorded; only the later steps run again (exactly as for a patch).
- **Verdict, rule VR-1/RX:** confirmed with VR-1's thresholds (at least 80% of the re-run replays correct, at most 20% of the controls). A low pass rate is **inconclusive, never refuted**, because a fault that repeats on every run (a persistent bug, wrong data at the source) would survive the re-run too.
- The patch stays first: re-execution is only a fallback. Imported traces are never re-executed (`can_reexecute` in the API): re-running Granite's copy of a step would test a different program from the one that produced the trace.
- The API reports `verify_method` (`patch` or `reexecute`) for every suspect, the interface labels the button "Re-run test", draws the suspect as "run again" in the replay plan, and shows rule VR-1/RX without a "refuted" line.

## Why the controls make this sound

If the suspect is innocent and sits *after* the origin, re-running it reproduces the wrong outcome: the test is inconclusive. If it sits *before* the origin, both arms re-run the origin as well, so the controls are fixed too and the test is inconclusive ("a step run after it, not this one, made the difference"). Only the step whose recorded output is the problem flips the outcome in the intervention arm and not in the controls.

## Consequences

- Positive: a suspect without a check can now be confirmed; the evaluation measures how much this recovers (benchmark v1, pre-registered in `research/eval/prereg-v3.md` before the code existed).
- Negative: it only confirms **transient** faults (a stale read, a sampling error, a value damaged in a hand-off). In the benchmark the injected faults are not injected again on a re-run, which is what makes them transient; this is stated with every result. It also costs model calls for the re-run suspect, and in recorded mode a re-run needs saved answers.
- It changes behaviour that tests fixed: SYS-ERR-05 and the API test that expected a refusal now check the method each suspect would use, and the refusal moved to imported runs (`test_integrations.py`).

## Alternatives considered

1. **Ask a language model for a corrected value.** Planned for FYP-2 as "the model suggests, Granite proves": every suggestion would still go through VR-1. Not done now because it needs a stronger model than the local 3B one and adds a model to the proof itself.
2. **Treat a low re-run rate as refuted (plain VR-1).** Rejected: it would clear steps with persistent bugs.
3. **Re-run without controls.** Rejected for the same reason as in ADR-006: benchmark v0 showed a single uncontrolled replay "confirms" innocent steps 9 times in 30.

## Evidence of understanding

To be filled in by the owner after the code walkthrough (what would change if the rule refuted on a low rate; why an upstream step is never confirmed).
