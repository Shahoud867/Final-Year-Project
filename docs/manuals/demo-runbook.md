# Demo runbook: FYP-1 Final

| | |
|---|---|
| Version | 2.0 (the Mid-1 version 1.1 is in the git history) |
| Date | 2026-12-02 |
| Slot | 15 minutes: a 5 to 7 minute talk (slides), then this demo (about 5 minutes), then questions |
| Rubric | Form 4: "Quality and robustness of live demo" (15) asks that completed modules work **beyond the happy path**; "Testing" (10) and "Tool / GenAI ownership" (5) are often asked during the demo |
| Checked | The recording script `apps/web/e2e/demo.video.ts` runs the Part A journey against the real API in recorded mode and passed on 2026-12-02. Parts B and C were not rehearsed by hand: **run the whole sheet once yourself before the evaluation** and correct any "Expected" cell that differs |

## Before the evaluation

| When | Do | Expect |
|---|---|---|
| Day before | `git pull` on the demo laptop; follow the [setup manual](setup-manual.md) sections 2 and 3; `cd apps/web && npm run build` | <http://127.0.0.1:8000> shows the Inbox; the sidebar says "Server online" and "Recorded cassette" |
| Day before | `pytest tests/system` | 24 passed |
| Day before | Every member runs part A alone once | About 5 minutes |
| Day before | Copy the backup video (`deliverables/stage-2-fyp1-final/granite_demo-video_fyp1-final_draft.mp4`) to the laptop **and** a phone | It plays offline |
| 10 minutes before | Start the server with a fresh database: from `apps/api`, `GRANITE_LLM_MODE=recorded GRANITE_DB_URL=sqlite:///demo.db GRANITE_STATIC_DIR=../web/dist uvicorn granite_api.main:app_from_env --factory --port 8000` (delete `demo.db` first) | An empty Inbox |
| 10 minutes before | Open three tabs: the product, the deck, GitHub → Actions | |
| 2 minutes before | Open <https://granite-demo.onrender.com> once to wake it | It answers within about a minute |

## Part A. One investigation (about 4 minutes)

| # | Do | Expected on screen | Say |
|---|---|---|---|
| A1 | **New run** → scenario **Silent price discrepancy** → Execution mode **Recorded cassette** → **Run workflow** | Run page `Run #W1023987`, status completed, a **Silent failure** notice; the reply promises a refund of $662.00 | The run finished, no error, a polite reply. Ordinary monitoring calls this healthy |
| A2 | Tab **Checks** | Under *Outcome checks*, **CHK-OUT-1** fails: observed 662, expected 662.23 from the catalogue | The check compares the refund with the shop's catalogue, which the workflow does not control |
| A3 | Tab **Trace**, then the **Investigate** link | The **Case file**: the causal map and five ranked suspects. Order Lookup first ("contradicts the source of truth", **Verify**); Refund Calculator second (**Verify**); Writer, Policy and Intake with **Re-run test** | Ranking follows the recorded data flow; no model is asked, and the injected fault is never read. Order Lookup's own check names the right price, so it can be patched; the others no check can correct, so they are tested by running them again |
| A4 | **Re-run test** on **Intake** | Experiment on Intake: **Inconclusive**, rule **VR-1/RX**; the replay plan shows "Intake run again". Re-run 5/5 correct, controls 2/2 correct | Re-running Intake fixes the outcome, but so do the controls that keep Intake's output: a later step made the difference. The rule never confirms that case and never refutes a step on a re-run |
| A5 | **Investigate** (budget 21) | Experiment on Order Lookup: **Confirmed**; the side panel shows **5/5** with the fix, **0/2** without, 95% interval 57%–100% | Rule VR-1, fixed before any result: at least 80% with the fix and at most 20% without. The controls show it was the fix, not luck |
| A6 | **Record your decision** → your name → **Accept** | Level **V3 of V3: human-confirmed** | A person closes the finding, never the software |
| A7 | **Export regression test** | A zip downloads (case JSON, pytest file, README) | It fails while the cause is present and passes once it is fixed (optional: run it in a terminal, see C2) |

## Part B. Beyond the happy path (about 1 minute; pick two)

| # | Case | Do | Expected | Test |
|---|---|---|---|---|
| B1 | Clean run, no false alarm | **New run** → **Clean baseline** → Recorded | Completed, refund $662.23, every check passes, **no finding** | SYS-CORE-02 |
| B2 | Invalid input | **New run**: message `hi`, order `12` | Refused before sending, one message per field | SYS-ERR-01 |
| B3 | A fault that changes nothing | Scenario **Cancelled-order edge case** | A step check fails but the outcome is right: **no finding** | hand-checked |
| B4 | Skipping the process | On a new finding, `/docs` → `POST /api/findings/{id}/reviews` with `accept` before any verdict | 409 "Action not allowed in this state" | SYS-ERR-03 |
| B5 | The results | **Evaluation** → benchmark v1 | The top-1 table by coverage and the "Can a confirmed verdict be trusted?" table | API tests |

## Part C. If asked (code and process)

| Show | Where | Point |
|---|---|---|
| C1 The verdict rule | `packages/granite_core/granite_core/verification.py`, `decide` | Thresholds are named constants; `reexecute=True` turns a refutation into inconclusive; the decision table is tested row by row |
| C2 The regression test | unzip the export, then `GRANITE_REGRESSION_FAULT=stale_price pytest test_granite_<id>.py` (fails), then without the variable (passes) | The test protects the checks and the fix |
| C3 CI | GitHub → Actions → CI on `main` | Five jobs including the browser test; CD then deploys |
| C4 Forms | report Appendices A and B | Each action and each tool, with evidence |

## If something fails

| Failure | Do |
|---|---|
| The laptop's server will not start | Use <https://granite-demo.onrender.com> (woken beforehand); same build, same recorded answers |
| The browser or projector fails | Play the backup video; it is the same journey recorded from the real system |
| A step shows "needs model answers that are not in the recording" | You changed the task text: use the scenario as given, or say that recorded mode only replays saved answers and that live mode needs Ollama |
| Investigate is slow | It runs 7 to 21 replays; in recorded mode it takes seconds. Wait, or show the finished case from the hosted demo |
| A panel member asks for a live model | Live mode needs Ollama with `llama3.2:3b` on the laptop (about 6 seconds per model call on this hardware); offer to show one live run after the demo |

## Questions to expect

The full bank with answers is [`docs/manuals/defense-qa-fyp1-final.md`](defense-qa-fyp1-final.md).
