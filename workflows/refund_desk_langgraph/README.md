# Refund Desk on LangGraph

The Refund Desk's five agents (`workflows/refund_desk`) wired as a LangGraph `StateGraph`, so the LangGraph adapter of
the SDK (`packages/granite_sdk`, ADR-016) has a real workflow to work on. The nodes are named `s1` to `s5` and call the
same step functions with the same prompts, so the Refund Desk's checks apply unchanged and its recorded answers replay.

- `run_with_langgraph(task, llm)`: LangGraph executes the graph; the run is recorded as a Granite trace (runtime `langgraph`).
- `build_workflow()`: the graph's nodes as a Granite workflow, which Granite runs and replays (`refund_desk_langgraph`).

It is its own package because Refund Desk may import only `granite_core` (architecture rule, `scripts/check_architecture.py`).
