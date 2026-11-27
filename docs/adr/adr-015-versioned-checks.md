# ADR-015: Checks are edited as append-only versions; the newest version applies to new work

| | |
|---|---|
| Status | proposed |
| Date | 2026-12-05 |
| Owner | Noor (planned owner of checks) |
| Reviewers | Shahoud, Saif |
| Related | F3 (check editor), change C-09, `apps/api/granite_api/services/checks.py`, `services/definitions.py` |

## Context

Checks lived only in code. The check editor of the original FYP-1 plan lets an analyst write or change a check without
a release, but a stored finding must not change because a check changed after it was made.

## Decision

A saved check is a new row in `check_versions`, numbered after the code's version and earlier versions; nothing is
updated in place. One function (`definitions.definition`) assembles the checks that apply: the code's, then the newest
editor version of each id (which may switch a check off), then checks that belong to one imported run. Runs, replays,
investigations and the dry run all ask it. Stored check results keep the version they were made with. An expression is
validated before it is saved: it must compile in the check language, name a step of the workflow and call only truth
functions the workflow has.

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| Edit checks in place | A finding could be explained by a check that no longer exists in that form |
| Re-evaluate old runs with the new version | Silently changes what reviewers already decided on |

## Consequences

An experiment started after an edit judges its replays with the edited checks. The editor is per workflow, not per run.

## Evidence of understanding (handbook C.14.1)

To be written by the owner.
