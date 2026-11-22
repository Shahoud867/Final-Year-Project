# docs/adr: architecture decision records

One file per decision: `adr-NNN-slug.md`, numbered in order, never renumbered or deleted. Copy [`adr-000-template.md`](adr-000-template.md).

- A replaced decision keeps its file and gets `Status: superseded by ADR-NNN`.
- ADR-001 to ADR-010 are Mid-1 deliverables (titles in master plan section 25). Two members review each ADR.
- ADR-011 to ADR-013 belong to the FYP-1 Final: corrections taken from the failed check, the Phoenix and Langfuse connectors, and the re-execution test. Each still needs its owner and reviewers.
- ADR-014 to ADR-016 belong to change C-09 (the pre-C-05 FYP-1 items, built after the Final): redaction with a vault, versioned checks, the LangGraph adapter. Proposed; the supervisor decides on C-09.
- The report's design chapter links to the ADRs instead of repeating them.
