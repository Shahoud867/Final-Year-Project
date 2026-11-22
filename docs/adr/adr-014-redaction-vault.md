# ADR-014: Store personal data as tokens, keep the originals in a separate vault

| | |
|---|---|
| Status | proposed |
| Date | 2026-12-05 |
| Owner | Shahoud (planned owner of F18 and D-07) |
| Reviewers | Noor, Saif |
| Related | FR-SEC-01, NFR-08, defect D-07, change C-09, `apps/api/granite_api/services/privacy.py`, `packages/granite_core/granite_core/redaction.py` |

## Context

FR-SEC-01 requires that personal data is redacted before a trace is stored. D-07 recorded why it was not done: recorded
model answers are keyed by the exact prompt, so a replay built from a redacted trace asks a different question and
misses the recording, and checks that compare an e-mail with the shop's records would fail on a token.

## Decision

Checks run on the original values. Everything written to the database (trace, task input, check results, findings,
hypotheses, replays, evidence) passes through one redactor per run, which replaces e-mail addresses, CNIC numbers,
card-like numbers and phone numbers with stable tokens and keeps token -> original in `redaction_vault`. No endpoint
returns the vault. Replays, investigations, the dry run of a check and the regression export restore the originals;
everything shown to a person stays redacted. On by default; `GRANITE_REDACT=0` switches it off. Runs sent to Phoenix or
Langfuse go out with original values, because the platform is the team's own trace store.

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| Redact the stored trace only | Replays and the ownership check break (D-07) |
| Encrypt the vault | No encryption library is a dependency yet; separation in a table no endpoint reads is the first step. Revisit with the hosted database |
| Redact at display time only | The database would still hold the data, which is what FR-SEC-01 forbids |

## Consequences

Evidence hashes cover the redacted payload, so they still verify. Searching runs by an e-mail no longer works. Anyone
with database access can read the vault; that is the limit of this decision.

## Evidence of understanding (handbook C.14.1)

To be written by the owner.
