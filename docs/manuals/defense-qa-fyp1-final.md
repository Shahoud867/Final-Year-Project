# Defense questions and answers: FYP-1 Final

| | |
|---|---|
| Version | 1.0, 2026-12-02 |
| Use | Practise aloud. Answer in two or three sentences, then point to the evidence. If you do not know, say so and say where it is recorded |
| Rule | Every number here is in a results file or the report. Do not round up, and do not claim anything the "Limits" answers rule out |

The handbook's sample question bank (Appendix B) asks about the closest existing work, the hard part, one requirement and its test, why this architecture, who wrote a file, what the tool did, one failed test, the metric that proves usefulness, and one decision each member made. Each section below covers one of these areas.

## 1. Problem and research

**Q1. What problem do you solve, in one sentence?**
A team of AI agents can finish a task with no error and still give a wrong answer; Granite finds which step caused it and proves it by replay, and a person decides. Evidence: the stale-price example, report Chapter 1.

**Q2. What is the closest existing work, and what gap remains?**
Research: failure-attribution methods evaluated on the Who&When benchmark (Who&When itself, AgenTracer, CHIEF, EMFA, DoVer). Several of them also use counterfactual replay or intervention. Products: Langfuse, Arize Phoenix and LangSmith trace and score runs, but none tells you which step caused a wrong answer and proves it with controls. Our gap: verification by controlled replay against a source of truth, with a pre-registered verdict rule, on a running system, with a person deciding. Most attribution papers score logs offline and stop at a guess.

**Q3. Isn't this what DoVer already does?**
DoVer also intervenes and re-runs to test failure hypotheses. Our differences: executable checks against an independent source of truth for detection; deterministic attribution with no model; a fixed verdict rule with controls (VR-1) that we measured against a single uncontrolled replay (0 of 30 against 9 of 30 chance confirmations); and a self-hosted product. We say "close prior work" in the report, not "first".

**Q4. Why not just ask a strong LLM which step failed?**
We measured that baseline. An open 3B model shown the whole trace was right in 10 of 30 cases, and a 7B model in 0 of 30: it blamed the Policy step every time, and we put no fault there. We had predicted the 7B would beat the 3B, and we report that this was wrong. Given the kept checks too, the 7B got 12 of 30 where Granite's ranking got 24 on the same cases. These are two small models and one prompt; a frontier model would likely do better, and FYP-2 will test one. But a judge gives a guess, not a proof: a confirmed verdict was never wrong in our runs, and a judge's answer cannot tell you when to trust it.

**Q5. Which recent work influenced the design?**
Who&When (the benchmark format and the step-level framing), DoVer and AgenTracer (intervention and counterfactual replay), and MP-Bench (2026), which argues failures can have several defensible causes; that is why FYP-2 labels every plausible cause and reports top-3 as well as top-1.

## 2. Complex computing problem

**Q6. Which part is technically hard?**
Deciding a cause under non-determinism: a model can answer differently on every run, so one re-run proves nothing. VR-1's controls separate "the fix worked" from "the model was lucky". Second, attribution when checks are missing: the ranking must work from the data flow alone (82% at 40% of checks against 44% for the baseline). Third, testing a step that no check can correct, which is the new re-execution test.

**Q7. Why is this not a course project?**
It combines program analysis (a sandboxed check language built on Python's syntax tree), causal reasoning over a recorded data-flow graph, a statistical decision rule, an evaluation with ablations and pre-registration, and a deployed product with CI/CD, connectors and security controls.

## 3. Requirements and design

**Q8. Pick one requirement and show its acceptance test.**
FR-VER-06 (the re-execution test): `packages/granite_core/tests/test_experiment.py::test_reexecuting_the_poisoned_step_confirms_it_without_any_patch` and `test_reexecuting_an_innocent_later_step_is_inconclusive_never_refuted`; the refusal for imported runs is `apps/api/tests/test_integrations.py`. The generated trace `docs/plan/requirements-trace.md` maps all 43 traced requirements to code and tests, and CI fails if it drifts.

**Q9. What changed since the proposal and why?**
The workflow was redefined around a verified finding (proposal feedback A5). After Mid-1 the scope was revised (C-05, approved): five items that remove "you wrote the fault, the check and the fix", plus the Phoenix and Langfuse integrations (C-07). We dropped the SDK, a second Math workflow, PDF export, a check editor and an AI fix-suggestion agent from FYP-1. Every change is in `docs/registers/change-log.md`.

**Q10. Why this architecture? What breaks if a component fails?**
A modular monolith (ADR-001): the core library holds all decisions and imports no web, database or network code (checked in CI), so the evaluation calls exactly what the product calls. If the model is down, a run ends "errored" with a reason (SYS-ERR-07); if the database restarts, interrupted work is marked failed, not lost (SYS-REL-01); if the hosted demo sleeps, the laptop runs the same build offline.

**Q11. Which dependency is most risky?**
The local model: answers change with the model version and prompts. That is why every answer is recorded in a cassette, prompt changes are detected in CI (defect D-10 guard), and results carry SHA-256 hashes of the source files.

## 4. How Granite works (be ready to draw these)

**Q12. How does attribution rank suspects?**
From the symptom step it walks the recorded data flow backwards, scores each ancestor by the evidence it left (its own check against the source of truth, a contract it broke, a value that changed between producer and consumer), and ranks them. No model is asked, and the injected fault's ground truth is never read. Code: `granite_core/attribution.py`; ADR-005.

**Q13. Where does the corrected value for a replay come from?**
From the failed check itself (ADR-011): a check like `approx(s4.refund_amount, sum(...))` already contains the correct value on its right-hand side, so Granite patches that field. We removed every hand-written repair rule.

**Q14. Explain the re-execution test and why it cannot confirm an innocent step.**
When no check names a correct value, Granite runs the suspect again fresh (5 replays), against controls that keep its recorded output (2 replays). A step after the origin, re-run, still produces the wrong outcome. A step before the origin re-runs the origin too, but so do its controls, so both arms come out right and it is not confirmed. Measured: 0 of 20 innocent upstream steps confirmed. A low rate is inconclusive, never refuted, because a persistent bug survives a re-run.

**Q15. Why five replays and two controls? Why 80% and 20%?**
Fixed in advance in the master plan as a trade-off between cost and certainty on a laptop; the Wilson interval is shown with every verdict so the uncertainty is visible (5/5 gives 57–100%). FYP-2 can raise N where the cost allows.

## 5. Evaluation and results

**Q16. What metric proves usefulness?**
Two: top-1 attribution when checks are missing (96% with verification and re-run, 82% ranking, 44% earliest failing check, at 40% coverage) and the precision of confirmed verdicts (191 of 191 right, none wrong). Say this before they ask: the 191 are repeated check subsets of 30 faulty runs, not 191 separate failures, so the printed intervals are too narrow. Report Chapter 7, Evaluation.

**Q17. Isn't this circular? You wrote the faults and the checks.**
Partly, yes, and we say so. We measured how much it matters by removing checks: at 100% coverage a trivial baseline ties us, which is why we report the reduced levels. The faults are three different kinds entering at different places. The real answer is FYP-2's first study: a system whose failures come from the model, labelled blind.

**Q18. At 100% coverage the simple baseline ties you. So what does Granite add?**
Nothing on ranking at full coverage, and we report that. Real systems never have a check on every step; Granite's value shows as checks go missing, and its verification tells you which answers to trust.

**Q19. Verification didn't improve accuracy in v0. Why?**
Because corrections come from checks: with the origin's check removed, nothing could test the origin, so it was skipped. We found this in v0, pre-registered v1, and added the re-execution test, which raised verified top-1 from 82% to 96% at 40% coverage.

**Q20. Did you change the method after seeing the results?**
Yes, openly: the re-execution test was designed after v0, and v1 was pre-registered (`prereg-v3.md`, hashed) before the code existed and before it ran. The finding that confirmations were never wrong was first noticed when re-reading v0, so it is labelled exploratory for v0 and pre-registered (E7) for v1.

**Q21. One clean run was flagged. Is that a false alarm?**
It is a genuine error by the model (it told the customer $4,047.67, wrongly added), which nobody injected; Granite caught it. We still report it as "1 of 10 clean runs flagged".

**Q22. Why did the re-execution test fail on task #W1326557?**
Both arms failed in every replay for that task, so something later in the run fails consistently for that order; neither the re-run nor the controls could pass, and the verdict was inconclusive, not wrong.

**Q23. Ten tasks is tiny. What can you claim?**
Early evidence with wide intervals, reported as such. Claims are limited to this workflow, these faults and this model. FYP-2 runs 100+ tasks on a different system.

**Q24. What is the cost?**
About 7 replays per investigation with all checks, about 10 with 40% of checks and re-execution (against 3 with patches only, which confirms far less). Each replay re-runs only the steps after the suspect.

## 6. Testing

**Q25. Show one failed test or edge case.**
Change `CONFIRM_MIN_RATE` in `verification.py` to 0.9 and run `pytest packages/granite_core/tests/test_verification.py`: decision-table rows fail by name. Edge cases in the demo: a clean run raises nothing, a cancelled order with a wrong step but a right outcome raises nothing, invalid input is refused per field, a decision before a verdict is refused (409).

**Q26. How many tests, at what levels?**
Unit and property (core), integration (Refund Desk, API, connectors), black-box system tests over HTTP, component and accessibility tests, and a Playwright browser test of the whole journey in CI. Counts and coverage: report Chapter 8.

**Q27. Tests and code came from the same AI process. Doesn't that make coverage meaningless?**
Coverage shows the code does what was intended, not that the intent is right. The intent is checked separately: the decision table was written from the master plan before code, the browser test checks real screens, and the benchmarks check behaviour against ground truth the code never sees.

## 7. Tools and GenAI ownership (each member must answer for their module)

**Q28. What exactly did the AI tool do? What did you add?**
It wrote most of the code, tests and drafts in logged sessions (Form 13, 32 sessions). It also helped write the master plan, where the verdict rule, the attribution design and the protocol were fixed before coding, and it drafted the re-execution test's design and both pre-registrations with their predictions. Do not claim those as your own ideas. State what you did yourself: the problem and direction, agreeing the scope with the supervisor, the live checks you ran, and what you reviewed and can change. Then answer for your own module: what it does, one design decision, one edge case, and what you would change.

**Q29. How did you verify the AI's output?**
By running it at every level, by pre-registered studies with ground truth hidden from the method, and by tracing every number to a results file. Add only checks you did yourself, for example Noor's live Langfuse verification, which found that the v4 API had changed (PR #13). Before the evaluation, each member should re-run one result offline and read its per-run table, so this answer is true for them.

**Q30. Is the LLM part of your contribution?**
No. The model is part of the workflow under investigation. Granite's detection, attribution and verification call no model.

## 8. Limits, ethics, practice

**Q31. What are the main limitations?**
Our faults and workflow; ten tasks; one small model; the re-execution test confirms transient faults only; imported traces cannot be re-executed; usability not yet tested with outside users; personal data not redacted before storage (FYP-2).

**Q32. Ethical issues?**
Findings are advisory and a person decides; synthetic data only on the public demo; faults injected only into our own workflow; dataset licences recorded; usability participants will give consent.

**Q33. Who would use it, and why not Langfuse alone?**
Agent developers and QA reviewers who already trace runs in Langfuse or Phoenix. Granite reads those traces and writes its verdict back, so it adds proof to the tools they use rather than replacing them.

**Q34. Does "Verified Repair and Recovery" in your title mean it fixes itself?**
No. Granite derives or tests a correction for the suspect step, shows by replay that it fixes the outcome, and shows the corrected run; a person decides whether to apply it. The report states this.

## 9. FYP-2

**Q35. What is the FYP-2 evaluation plan?**
E1: a tau-bench retail agent with natural failures, 100+ tasks, blind labels, same baselines and coverage levels. E2: coverage ablation. E3: Who&When logs compared with published methods. E4: a LangGraph workflow not written for Granite. E5: a user study with 5+ people (SUS ≥ 68). E6: cost. All pre-registered. Report Chapter 10, Testing and Validation Plan.

**Q36. What if the retail agent is not feasible?**
A one-week spike decides; if it fails, the LangGraph adapter with an outside workflow carries E1, and the cut order in report Chapter 10 protects it.

## 10. Individual (prepare your own answers before the evaluation)

| Member | Module to explain | One decision to defend | Edge case to show |
|---|---|---|---|
| Shahoud | Refund Desk, faults, regression export, interface | Why corrections come from checks (ADR-011) | The cancelled-order run that raises no finding |
| Noor | Checks and check language, attribution, evaluation harness, Langfuse connector | Why the ranking uses no model (ADR-005) | A hostile check expression refused |
| Saif | Verification rule, lifecycle, API, Investigate, CI/CD | Why a re-run never refutes (ADR-013) | A decision before a verdict refused (409) |
