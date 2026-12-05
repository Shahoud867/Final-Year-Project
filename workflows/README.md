# workflows

The systems under test that Granite investigates. Owner: Shahoud.

- `refund_desk/` (Mid-1): five-step refund workflow on the tau-bench retail data
- `math_crew/`: four agents on GSM8K word problems (F11, change C-09); it makes its own mistakes as well as the planted ones
- `refund_desk_langgraph/`: the Refund Desk wired as a LangGraph graph, for the LangGraph adapter (F13, ADR-016)

Prompts are versioned files (`prompts/<agent>/<version>.md`) and live inside each workflow. Seed data they need comes from `data/seed/`.
