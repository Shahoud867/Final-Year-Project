# ADR-016: Run LangGraph nodes under Granite's runner for replay; use LangGraph's own checkpoints only as a cross-check

| | |
|---|---|
| Status | proposed |
| Date | 2026-12-05 |
| Owner | Shahoud (planned owner of the SDK) |
| Reviewers | Noor, Saif |
| Related | F13, ADR-002 (own runner first), change C-09, `packages/granite_sdk/granite_sdk/langgraph.py`, `workflows/refund_desk_langgraph/refund_desk_langgraph/graph.py` |

## Context

ADR-002 chose Granite's own runner because verification needs exact control over which steps run, with which inputs and
seeds. The original FYP-1 plan still asked for a LangGraph adapter so that workflows built on LangGraph can be
investigated.

## Decision

`trace_graph` runs a compiled graph with LangGraph and records each node update as a Granite step, with reads pointing
at the node that last wrote each state key. `workflow_from_graph` turns the same graph's nodes into a Granite
`WorkflowDef`, so Granite's runner freezes, patches and replays them exactly as for its own workflows. `fork_replay`
offers LangGraph's checkpoint fork (overwrite a node's output and resume) for checking a fix inside the user's own
setup, but verdicts come from Granite's replays. A node that calls a model asks through Granite's step context, so its
calls are recorded and can be replayed offline.

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| Base verification on LangGraph checkpoint forks | Seeds, controls and recorded answers would depend on the user's checkpointer and model wiring |
| Wrap LangGraph's internal node objects | Breaks across LangGraph versions; the adapter uses only `builder.nodes[name].runnable`, `stream(..., "updates")`, `get_state_history` and `update_state` |

## Consequences

Linear graphs replay fully; a graph with branches replays the path the recorded run took. Refund Desk on LangGraph
gives the same answers as the native workflow from the same recording, which benchmark v2 measures (E12).

## Evidence of understanding (handbook C.14.1)

To be written by the owner.
