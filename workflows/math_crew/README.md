# Math Crew

Granite's second system under test (feature F11 of the master plan, version 1.1): four agents solve grade-school
maths word problems from GSM8K. Three of the steps call a language model, so the workflow makes **its own mistakes**
as well as the planted ones; that is its purpose next to Refund Desk.

| Step | Agent | Kind | Reads | Produces |
|---|---|---|---|---|
| s1 | Reader | LLM | `task.question` | `quantities`: each number the problem gives |
| s2 | Planner | LLM | `task.question`, `s1.quantities` | `expression`: one arithmetic expression |
| s3 | Calculator | tool | `s2.expression` | `value`: the expression evaluated safely |
| s4 | Writer | LLM | `task.question`, `s3.value` | `answer`: one sentence with the number |

Source of truth: the reference answer of each problem in `data/seed/gsm8k_v1` (MIT licence). Faults:
`wrong_operator` (Planner), `calculator_drift` (Calculator) and `handoff_drift` (the value is changed on its way to
the Writer). Recorded answers are in `data/cassettes/math_crew_v1.json`.
