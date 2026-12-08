<div align="center">

<img src="apps/web/public/granite-logo.png" alt="Granite Logo" width="112" height="112" />

# Granite

### Evidence-First Investigation Workbench for Multi-Agent LLM Workflows

**Find the failure. Prove the cause. Verify the fix.**

*A Self-Healing Multi-Agent System for Semantic Error Diagnosis, Verified Repair and Recovery (F26-060 · FAST-NUCES Islamabad)*

<p>
  <a href="https://granite-demo.onrender.com"><img src="https://img.shields.io/badge/Live%20Demo-granite--demo.onrender.com-0A66D6?style=for-the-badge&logo=render&logoColor=white" alt="Live Demo" /></a>
  <a href="https://github.com/Shahoud867/Final-Year-Project/releases/tag/v0.2.0"><img src="https://img.shields.io/badge/Release-v0.2.0-10243E?style=for-the-badge&logo=github&logoColor=white" alt="Release v0.2.0" /></a>
  <a href="https://github.com/Shahoud867/Final-Year-Project/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Shahoud867/Final-Year-Project/ci.yml?branch=main&style=for-the-badge&label=CI&logo=githubactions&logoColor=white" alt="CI Status" /></a>
  <a href="https://github.com/Shahoud867/Final-Year-Project/actions/workflows/cd.yml"><img src="https://img.shields.io/github/actions/workflow/status/Shahoud867/Final-Year-Project/cd.yml?branch=main&style=for-the-badge&label=CD&logo=docker&logoColor=white" alt="CD Status" /></a>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/FastAPI-0.110%2B-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=10243E" alt="React 19" />
  <img src="https://img.shields.io/badge/TypeScript-6.0-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Tests-672%20Automated-1A8C3C?style=flat-square&logo=pytest&logoColor=white" alt="672 Automated Tests" />
  <img src="https://img.shields.io/badge/License-Unlicensed%20(Pending)-5A564E?style=flat-square" alt="License Pending" />
</p>

<p>
  <a href="#overview">Overview</a> ·
  <a href="#product-preview">Product Preview</a> ·
  <a href="#system-architecture">Architecture</a> ·
  <a href="#diagnosis-methodology">Methodology</a> ·
  <a href="#getting-started">Quick Start</a> ·
  <a href="#api-documentation">API Reference</a> ·
  <a href="#performance-and-evaluation">Benchmarks</a> ·
  <a href="#roadmap">Roadmap</a>
</p>

</div>

---

## Table of Contents

- [Overview](#overview)
  - [Problem Statement](#problem-statement)
  - [Solution and Value Proposition](#solution-and-value-proposition)
  - [Implementation Status](#implementation-status)
- [End-to-End Investigation Pipeline](#end-to-end-investigation-pipeline)
- [Key Features](#key-features)
- [Product Preview](#product-preview)
- [System Architecture](#system-architecture)
  - [Architectural Boundaries](#architectural-boundaries)
  - [End-to-End Request Sequence](#end-to-end-request-sequence)
- [Diagnosis Methodology](#diagnosis-methodology)
  - [Deterministic Value-Provenance Attribution](#deterministic-value-provenance-attribution)
  - [Safe AST Check DSL and Check-Derived Interventions](#safe-ast-check-dsl-and-check-derived-interventions)
  - [VR-1 and VR-1/RX Controlled Counterfactual Replay](#vr-1-and-vr-1rx-controlled-counterfactual-replay)
  - [Finding Lifecycle and Verification Ladder](#finding-lifecycle-and-verification-ladder)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation from Source](#installation-from-source)
  - [Environment Configuration](#environment-configuration)
  - [Running the Application](#running-the-application)
  - [Running with Docker](#running-with-docker)
  - [Verifying the Installation](#verifying-the-installation)
- [Usage Guide and Integrations](#usage-guide-and-integrations)
  - [Web Workbench Workflow](#web-workbench-workflow)
  - [Instrumenting Custom Agents with Granite SDK](#instrumenting-custom-agents-with-granite-sdk)
  - [Connecting Arize Phoenix and Langfuse](#connecting-arize-phoenix-and-langfuse)
- [API Documentation](#api-documentation)
- [Database Architecture](#database-architecture)
- [Testing and Quality Gates](#testing-and-quality-gates)
- [Performance and Evaluation](#performance-and-evaluation)
- [Deployment Guide](#deployment-guide)
- [Security and Privacy](#security-and-privacy)
- [Troubleshooting and Known Limitations](#troubleshooting-and-known-limitations)
- [Roadmap](#roadmap)
- [Contributing and Development Guidelines](#contributing-and-development-guidelines)
- [License](#license)
- [Acknowledgements and Team](#acknowledgements-and-team)

---

## Overview

**Granite** is a self-hosted investigation workbench for multi-agent LLM workflows. Given a completed run that produced a wrong answer without raising an error, Granite detects the silent failure via executable checks against an independent source of truth, traces the error backward along declared data-flow edges to rank the originating step deterministically, verifies that suspect through controlled counterfactual replays (**VR-1** / **VR-1/RX**), records tamper-evident **SHA-256** evidence for human sign-off, and exports a standalone `pytest` regression case so the failure stays fixed.

It is built for engineers, QA reviewers, and researchers developing multi-agent applications (such as customer-support automation, back-office pipelines, or LangGraph systems) who need causal proof rather than another unverified LLM-as-a-judge guess—and who want to run entirely offline or on local infrastructure at zero cost.

### Problem Statement

Modern multi-agent pipelines fail **silently**:

1. **No exception is raised.** A tool returns an outdated price, an intake agent drops an item from a multi-item request, or a value drifts in transit between agents. Downstream steps operate faithfully on corrupted inputs and output a polite, fluent, wrong answer.
2. **Tracing alone does not pinpoint causation.** Observability tools record spans, but locating *where* a semantic error originated across a multi-step DAG—rather than *where* it surfaced—remains manual and error-prone.
3. **LLM judges and single re-runs are unreliable under nondeterminism.** Asking another LLM to guess the faulty step performed poorly in our live benchmarks (`0/30` trace-only for `qwen2.5:7b`; `10/30` for `llama3.2:3b`), and a single successful replay proves little when stochastic decoding can flip an innocent step by luck (`9/30` false confirmations on placebo steps without controls).

### Solution and Value Proposition

Granite separates **detection**, **attribution**, **causal verification**, and **human governance** into a deterministic, auditable loop:

| Stage | How Granite Works | Why It Matters |
|---|---|---|
| **1. Detect (`V0`)** | Evaluates AST-whitelisted checks (`granite_core.dsl`) against external sources of truth; missing fields emit `ABSTAIN`, never silent `PASS`. | Catches silent semantic failures with zero LLM judgement. |
| **2. Trace (`V1`)** | Walks recorded `reads` edges backward from the symptom step and scores ancestors deterministically (`truth_mismatch` → `consistent`). | Byte-identical suspect ranking with **0 LLM calls** (`p95 = 2.94 ms` on a 50-step trace). |
| **3. Verify (`V2`)** | Freezes prefix steps, derives atomic patches directly from failed checks (`ADR-011`) or re-executes unchecked suspects (`VR-1/RX`, `ADR-013`), and runs **`N` intervention replays vs `M` unpatched controls** with a regression guard and Wilson 95% CI. | Eliminates lucky re-runs: **0/191 wrong confirmations** across live benchmark v1 and **96% top-1 accuracy** even at 40% step-check coverage. |
| **4. Decide & Guard (`V3`)** | Enforces an 11-state review lifecycle, hashes every evidence record with canonical-JSON `SHA-256`, supports one-click recovered runs, writes verdicts back to Phoenix/Langfuse, and exports PDF reports and runnable `pytest` regression bundles. | Turns each incident into durable team memory and a CI gate. |

### Implementation Status

Granite is currently at **FYP-1 Final (`v0.2.0`)**. Every capability below is classified strictly against verified source code and recorded runs:

| Status | Capabilities |
|---|---|
| **Implemented & Verified** | Pure-Python `granite_core` engine (Trace v1, AST Check DSL, lineage DAG, provenance attribution, check-derived interventions, VR-1 & VR-1/RX replay verification, budgeted investigation orchestrator, 11-state lifecycle, SHA-256 evidence ledger, token-vault PII redaction, LLM fix suggestion, pytest regression generator); 3 runnable workflows (`refund_desk`, `math_crew`, `refund_desk_langgraph`); `granite_sdk` (`Tracer` + LangGraph `trace_graph` / `workflow_from_graph` / `fork_replay`); `granite_connectors` (Arize Phoenix REST v1 live-verified, Langfuse Cloud v4 OTLP/v2/v3 live-verified, Who&When ICML 2025 converter); FastAPI backend (39 routes, 20 SQLAlchemy tables, ReportLab PDF export); React 19 + TypeScript workbench (light/dark, WCAG AA tested); 672 automated tests; Docker + GitHub Actions CI/CD live on Render (`v0.2.0`). |
| **Partially Implemented / Known Limits** | PostgreSQL URLs are supported via SQLAlchemy configuration, but only SQLite has been integration-tested and Alembic schema migrations are not yet added (`D-08`). Verification supports single-step interventions; downstream masked dual-faults can cause a true upstream origin to be refuted (`D-19`). Free-tier Render deployment sleeps when idle and resets its ephemeral SQLite disk on restart. Rate limiting is in-memory per process (`D-11`). |
| **Planned (FYP-2)** | Hosted PostgreSQL + Alembic migrations; reviewer authentication (GitHub OAuth / role identity); external-oracle Retail Agent on 30+ `tau-bench` tasks for natural-failure evaluation (`RQ3`); Who&When Pro boundary study (`RQ4`); `granite-verify` GitHub Action; standalone OTLP GenAI receiver; multi-step intervention rules. |

---

## End-to-End Investigation Pipeline

The animation below illustrates an actual Refund Desk silent failure (`#W1023987`, `stale_price` fault at `s2 Order Lookup`) moving through all four Granite stages—from silent propagation through AST check detection, zero-LLM backward provenance ranking, and VR-1 controlled replay confirmation:

<div align="center">
  <img src="docs/assets/animations/granite-pipeline-flow.gif" alt="Animated End-to-End Silent Failure Investigation Pipeline" width="100%" />
</div>

---

## Key Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h4>Core Investigation Engine (<code>granite_core</code>)</h4>
      <ul>
        <li><strong>Deterministic AST Check DSL:</strong> Safe expression compiler (no <code>eval</code>) with hard AST node/depth limits, 12 built-ins, <code>truth.*</code> oracle bindings, and explicit <code>ABSTAIN</code> on missing fields.</li>
        <li><strong>Provenance-First Attribution:</strong> Walks declared <code>reads</code> edges backward from the symptom step with zero LLM calls and byte-identical rankings (<code>NFR-05</code>).</li>
        <li><strong>Check-Derived Interventions (ADR-011):</strong> Inverts failed <code>==</code> and <code>approx()</code> step checks into atomic field patches—eliminating hand-written per-step repair rules.</li>
        <li><strong>VR-1 &amp; VR-1/RX Controlled Replay:</strong> Compares <code>N</code> patched/re-executed replays against <code>M</code> unpatched controls with a regression guard and Wilson 95% confidence intervals.</li>
        <li><strong>Budgeted Auto-Investigation:</strong> Tests ranked suspects in order up to a configurable replay budget until one is confirmed or budget is exhausted.</li>
      </ul>
    </td>
    <td width="50%" valign="top">
      <h4>Workbench, SDK &amp; Integrations</h4>
      <ul>
        <li><strong>Evidence-First Web UI (<code>apps/web</code>):</strong> Triage Inbox (<code>V0–V3</code>), interactive Run DAG, Case File with sticky verdict rail, Fault Lab batch runner, Check Editor with live dry-run, Evaluation dashboard, and Light/Dark themes.</li>
        <li><strong>Tamper-Evident Ledger &amp; Exports:</strong> Canonical-JSON <code>SHA-256</code> evidence hashing with live integrity checks, Markdown / JSON / ReportLab PDF reports, and downloadable <code>pytest</code> regression ZIPs.</li>
        <li><strong>Token-Vault PII Redaction (FR-SEC-01):</strong> Replaces emails, Pakistani CNICs, card numbers, and phone numbers with stable tokens before storage while preserving replay fidelity via an isolated vault.</li>
        <li><strong>LangGraph &amp; Custom Agent SDK (<code>granite_sdk</code>):</strong> <code>Tracer</code> context manager, <code>trace_graph()</code>, <code>workflow_from_graph()</code>, and checkpoint <code>fork_replay()</code>.</li>
        <li><strong>Arize Phoenix &amp; Langfuse v4 Connectors:</strong> Bi-directional trace import, span export, and verdict write-back (span annotations / scores), plus Who&amp;When ICML 2025 import.</li>
      </ul>
    </td>
  </tr>
</table>

---

## Product Preview

### Interactive Workbench Walkthrough

Captured directly from the live Granite server running in offline recorded mode (`http://127.0.0.1:8000`):

<div align="center">
  <img src="docs/assets/animations/granite-workbench-demo.gif" alt="Granite Web Workbench Live Walkthrough" width="100%" />
</div>

### Key Screens

| Triage Inbox (`V0–V3` Queue + Quick-Look DAG) | Run Detail (Silent Failure + Interactive Data-Flow Graph) |
| :---: | :---: |
| <img src="docs/assets/screenshots/inbox-light.png" alt="Granite Triage Inbox" width="100%" /> | <img src="docs/assets/screenshots/run-trace-graph.png" alt="Granite Run Trace Graph" width="100%" /> |
| **Finding Case File (Sticky Verdict Rail + VR-1 Proof + Exports)** | **Fault Lab (Multi-Condition Batch Generator)** |
| <img src="docs/assets/screenshots/case-file-verdict.png" alt="Granite Finding Case File" width="100%" /> | <img src="docs/assets/screenshots/fault-lab.png" alt="Granite Fault Lab" width="100%" /> |
| **Evaluation Dashboard (Pre-Registered Benchmarks + Wilson CIs)** | **Versioned AST Check Editor (Live Syntax + Dry-Run)** |
| <img src="docs/assets/screenshots/evaluation-benchmarks.png" alt="Granite Evaluation Benchmarks" width="100%" /> | <img src="docs/assets/screenshots/check-editor.png" alt="Granite Check Editor" width="100%" /> |

<details>
<summary><strong>Preview Dark Theme (Finding Case File)</strong></summary>
<br />
<p align="center">
  <img src="docs/assets/screenshots/case-file-dark.png" alt="Granite Finding Case File Dark Mode" width="92%" />
</p>
</details>

---

## System Architecture

Granite is structured as a **modular monolith** ([ADR-001](docs/adr/adr-001-modular-monolith.md)) so all investigation logic stays framework-free, strictly typed, and testable in milliseconds, while a single FastAPI container serves both the HTTP API and the static React SPA:

<div align="center">
  <img src="docs/assets/diagrams/system-architecture.svg" alt="Granite Modular Monolith System Architecture" width="100%" />
</div>

### Architectural Boundaries

Every pull request runs [`scripts/check_architecture.py`](scripts/check_architecture.py), which parses the AST of all Python modules without executing them and fails CI on any forbidden import (**currently 0 violations across 41 files**):

| Package | Allowed Dependencies | Enforced Boundary |
|---|---|---|
| `granite_core` | Python stdlib (no `urllib`, `http`, `socket`, `sqlite3`, `subprocess`, `asyncio`), `pydantic` | Pure domain logic—zero web, database, or network I/O. |
| `granite_connectors` | Python stdlib (`urllib`), `pydantic`, `granite_core` | Isolates Phoenix, Langfuse, and Who&amp;When wire formats behind neutral `SpanRecord` objects. |
| `granite_sdk` | Python stdlib, `granite_core`, `langgraph` (optional) | Instruments external Python and LangGraph workflows with zero API/DB coupling. |
| `workflows/*` | Python stdlib, `granite_core` (`refund_desk_langgraph` also uses `granite_sdk`, `langgraph`) | Plug-in systems under test; adding a workflow never modifies `granite_core`. |
| `apps/api` | All internal packages + FastAPI, Uvicorn, SQLAlchemy, ReportLab | The **only** layer permitted to touch HTTP, SQLite/PostgreSQL, or background worker threads. |

### End-to-End Request Sequence

```mermaid
sequenceDiagram
    actor Analyst
    participant Web as React Web UI (apps/web)
    participant API as FastAPI Server (apps/api)
    participant Jobs as JobRunner (ThreadPool)
    participant Core as granite_core (Pure Python)
    participant LLM as Ollama / OpenAI / Cassette
    participant DB as SQLAlchemy + RedactionVault
    participant Ext as Phoenix / Langfuse

    Analyst->>Web: Start run (workflow, task, optional fault)
    Web->>API: POST /api/runs
    API->>DB: Persist queued Run + Job (PII tokenized)
    API-->>Web: 202 Accepted { job_id, run_id }
    API->>Jobs: Submit background run job

    Jobs->>Core: Execute workflow steps + record TraceV1
    Core->>LLM: Complete LLM steps (live or cassette)
    LLM-->>Core: Structured step outputs
    Core->>Core: Evaluate AST Checks (outcome + step)
    Core->>Core: Run deterministic provenance attribution (0 LLM calls)
    Jobs->>DB: Store redacted trace, check results, Finding (V1), SHA-256 Evidence
    Web->>API: Poll GET /api/jobs/{job_id} → succeeded

    Analyst->>Web: Click "Investigate" (N=5, M=2, budget=21)
    Web->>API: POST /api/findings/{id}/investigations
    API-->>Web: 202 Accepted { job_id, investigation_id }
    Jobs->>DB: Restore originals from RedactionVault (replay-only)
    Jobs->>Core: Derive patch from failed check (ADR-011) or VR-1/RX (ADR-013)
    Core->>LLM: Replay suffix N times (patched) + M times (unpatched control)
    Core->>Core: Apply Regression Guard + VR-1 rule + Wilson 95% CI
    Jobs->>DB: Persist Experiment, Replays, CONFIRMED Verdict (V2), SHA-256 Evidence

    Analyst->>Web: Accept finding (V3) & Write back verdict
    Web->>API: POST /api/findings/{id}/reviews → 201 Created
    Web->>API: POST /api/findings/{id}/writeback
    API->>Ext: Annotate origin span (Phoenix) or post score (Langfuse)
    Ext-->>API: 200 OK
```

---

## Diagnosis Methodology

### Deterministic Value-Provenance Attribution

Implemented in [`packages/granite_core/granite_core/attribution.py`](packages/granite_core/granite_core/attribution.py) ([ADR-005](docs/adr/adr-005-provenance-first-attribution.md)). When an outcome check fails at `symptom_step`, Granite walks the trace's declared `reads` DAG backward to discover all causal ancestors at graph distance $d$ and classifies each step from existing evidence:

| Evidence Class | Base Weight $w$ | Meaning |
|---|---|---|
| `truth_mismatch` | `1.0` | Step output contradicts a registered external source of truth. |
| `contract_fail` | `0.8` | Step violates its own local assertion/contract check. |
| `handoff_drift` | `0.7` | Step received a recorded input value different from what its upstream producer output. |
| `unknown` | `0.2` | Step has no defined check; can neither be cleared nor blamed. |
| `consistent` | `0.1` | Step's own contract passed; it faithfully propagated what it received. |

Each ancestor's provenance score decays gently with distance $d$ while preserving a floor for direct origin evidence ($w \ge 0.7$) so an upstream check failure on long chains never ranks below an unchecked downstream step:

$$\text{score}(k, d) = \begin{cases} \max\!\big(w_k \cdot 0.9^d,\; 0.2 + 0.05 \cdot 0.9^d\big) & \text{if } w_k \ge 0.7 \\ w_k \cdot 0.9^d & \text{otherwise} \end{cases}$$

When **no** ancestor has direct origin evidence ($w < 0.7$ everywhere), Granite falls back to structural betweenness centrality scaled by evidence weight (`method="structural"`) and explicitly flags the hypothesis for verification before trusting it.

### Safe AST Check DSL and Check-Derived Interventions

Implemented in [`dsl.py`](packages/granite_core/granite_core/dsl.py) ([ADR-004](docs/adr/adr-004-ast-check-dsl.md)) and [`interventions.py`](packages/granite_core/granite_core/interventions.py) ([ADR-011](docs/adr/adr-011-check-derived-interventions.md)):

- **Zero `eval()`:** Parses expressions with `ast.parse(..., mode="eval")` against a strict 30-node AST whitelist (`MAX_SOURCE_LEN=500`, `MAX_NODES=150`, `MAX_DEPTH=14`, no lambdas, loops, comprehensions, imports, `**`, or `_`-prefixed attributes).
- **Whitelisted Functions:** `approx`, `sum`, `len`, `round`, `abs`, `min`, `max`, `contains`, `number_in`, `pluck`, `all`, `any`, plus workflow-registered `truth.<fn>(...)` oracles.
- **Honest Abstention:** Missing step fields raise `MissingFieldError` → check status `ABSTAIN`, never silent `PASS`.
- **Automatic Patch Derivation (`ADR-011`):** Whenever a failing step check has the form `<step>.<field> == <expr>` or `approx(<step>.<field>, <expr>)` (including conjuncts inside `and`), Granite evaluates `<expr>` to construct an atomic single-field intervention—removing the need to hand-author repair rules (`REPAIRS = {}` on Refund Desk and Math Crew).

```python
# Example Refund Desk outcome check (CHK-OUT-1)
approx(number_in(s5.message), truth.catalog_total(pluck(s3.items_to_refund, 'item_id')))

# Example step check (CT-LOOKUP) — automatically derives patch for s2.items on failure
s2.items == truth.catalog_items(s2.items)
```

### VR-1 and VR-1/RX Controlled Counterfactual Replay

Implemented in [`verification.py`](packages/granite_core/granite_core/verification.py) ([ADR-006](docs/adr/adr-006-vr1-verdict-rule.md), [ADR-013](docs/adr/adr-013-reexecution-test.md)). To separate true causal fixes from LLM randomness, Granite freezes prefix steps (`s1..s_k`) and replays the suffix $N$ times under intervention (default `N=5`, max `10`) alongside $M$ unpatched controls (default `M=2`, max `5`):

<div align="center">
  <img src="docs/assets/animations/vr1-controlled-replay.gif" alt="Animated VR-1 and VR-1/RX Controlled Counterfactual Verification" width="100%" />
</div>

| Protocol | Intervention Mechanism | `CONFIRMED` | `REFUTED` | `INCONCLUSIVE` | `ERROR` |
|---|---|---|---|---|---|
| **`VR-1`** (Patch) | Patches failing step field from check (`ADR-011`), workflow rule, or optional LLM suggestion (`F15`). | $k/N \ge 0.80$ **and** $c/M \le 0.20$ | $k/N \le 0.20$ | All other completed $(k/N, c/M)$ pairs | Fewer than $N$ replays or $M$ controls completed |
| **`VR-1/RX`** (Re-Execution) | Used when no check names the expected value: re-runs the suspect step fresh vs reusing its recorded output in controls. | $k/N \ge 0.80$ **and** $c/M \le 0.20$ | *Never emitted* (a persistent bug also fails on re-run) | All other completed $(k/N, c/M)$ pairs (including $k/N \le 0.20$) | Incomplete replays/controls |

Every replay must also satisfy the **Regression Guard (`FR-VER-03`)**: all target checks must pass **and** zero checks that passed in the original run may regress. Every verdict is accompanied by its **95% Wilson score interval**.

### Finding Lifecycle and Verification Ladder

Implemented in [`lifecycle.py`](packages/granite_core/granite_core/lifecycle.py) (`11` states; illegal transitions raise `IllegalTransition` → HTTP `409`):

```mermaid
stateDiagram-v2
    [*] --> open : Outcome check fails (V0)
    open --> hypothesized : hypotheses_ready (V1)
    hypothesized --> verifying : verify_started
    hypothesized --> evidence_supported : evidence_supported (V1 · non-replayable import)
    verifying --> confirmed : verdict_confirmed (V2)
    verifying --> refuted : verdict_refuted
    verifying --> inconclusive : verdict_inconclusive
    verifying --> hypothesized : verify_error
    refuted --> verifying : verify_started (next suspect)
    inconclusive --> verifying : verify_started (increase N)
    confirmed --> accepted : review_accept (V3)
    confirmed --> rejected : review_reject (V3)
    inconclusive --> accepted : review_accept (V3)
    inconclusive --> rejected : review_reject (V3)
    evidence_supported --> accepted : review_accept (V3)
    evidence_supported --> rejected : review_reject (V3)
    accepted --> resolved : resolve (V3)
    accepted --> wont_fix : wont_fix (V3)
    rejected --> [*]
    resolved --> [*]
    wont_fix --> [*]
```

---

## Technology Stack

Every technology listed below is verified directly against `pyproject.toml`, `apps/web/package.json`, `Dockerfile`, and `.github/workflows/`:

| Layer | Technologies |
|---|---|
| **Core & Domain** | ![Python](https://img.shields.io/badge/Python_3.11+-3776AB?style=flat-square&logo=python&logoColor=white) ![Pydantic](https://img.shields.io/badge/Pydantic_v2-E92063?style=flat-square&logo=pydantic&logoColor=white) (zero web/DB/network dependencies) |
| **Backend & API** | ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white) ![Uvicorn](https://img.shields.io/badge/Uvicorn-2C5BB4?style=flat-square&logo=gunicorn&logoColor=white) ![ReportLab](https://img.shields.io/badge/ReportLab_PDF-10243E?style=flat-square) |
| **Frontend & UI** | ![React](https://img.shields.io/badge/React_19-61DAFB?style=flat-square&logo=react&logoColor=10243E) ![TypeScript](https://img.shields.io/badge/TypeScript_6-3178C6?style=flat-square&logo=typescript&logoColor=white) ![Vite](https://img.shields.io/badge/Vite_8-646CFF?style=flat-square&logo=vite&logoColor=white) `lucide-react`, self-hosted `@fontsource-variable/inter` & `jetbrains-mono` |
| **Database & Storage** | ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy_2.0-D71F00?style=flat-square&logo=sqlalchemy&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite_(tested)-003B57?style=flat-square&logo=sqlite&logoColor=white) (PostgreSQL URL supported via SQLAlchemy; untested—see [`D-08`](docs/registers/defect-list.md)) |
| **AI / Agent Runtimes & Observability** | ![Ollama](https://img.shields.io/badge/Ollama_(llama3.2:3b)-10243E?style=flat-square&logo=ollama&logoColor=white) ![LangGraph](https://img.shields.io/badge/LangGraph_1.0+-1C3C3C?style=flat-square&logo=langchain&logoColor=white) OpenAI-compatible HTTP endpoints, Arize Phoenix (REST v1), Langfuse Cloud v4 (OTLP/HTTP + v2/v3) |
| **Testing & Static Analysis** | ![Pytest](https://img.shields.io/badge/Pytest_%2B_Hypothesis-0A9EDC?style=flat-square&logo=pytest&logoColor=white) ![Vitest](https://img.shields.io/badge/Vitest_%2B_axe--core-6E9F18?style=flat-square&logo=vitest&logoColor=white) ![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white) `ruff`, `mypy --strict`, `bandit`, `pip-audit`, `eslint`, `tsc`, `npm audit`, `gitleaks` |
| **Infrastructure & CI/CD** | ![Docker](https://img.shields.io/badge/Docker_Multi--Stage-2496ED?style=flat-square&logo=docker&logoColor=white) ![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white) GHCR (`ghcr.io`), ![Render](https://img.shields.io/badge/Render-46E3B7?style=flat-square&logo=render&logoColor=10243E) |

---

## Project Structure

```text
Final-Year-Project/
├── packages/
│   ├── granite_core/            # Pure-Python core: trace, dsl, checks, attribution, VR-1/RX, lifecycle, redaction, evidence
│   ├── granite_connectors/      # Arize Phoenix REST v1, Langfuse Cloud v4 OTLP/v2/v3, Who&When ICML 2025 converter
│   └── granite_sdk/             # Python Tracer + LangGraph adapter (trace_graph, workflow_from_graph, fork_replay)
├── workflows/
│   ├── refund_desk/             # 5-step retail support workflow (tau-bench seed, 8 checks, 3 deterministic faults)
│   ├── refund_desk_langgraph/   # Identical 5-agent Refund Desk wired on LangGraph (40/40 parity verified)
│   └── math_crew/               # 4-step GSM8K word-problem workflow (4 checks, 3 faults + natural 3B failures)
├── apps/
│   ├── api/                     # FastAPI server (39 endpoints), SQLAlchemy 2.0 (20 tables), JobRunner, PDF & pytest export
│   └── web/                     # React 19 + TypeScript + Vite 8 workbench (light/dark, Vitest + axe + Playwright)
├── tests/system/                # 24 black-box HTTP system tests against a real server / container
├── research/eval/               # Pre-registered protocols (prereg-v1..v4), benchmark runners, NFR profiler, raw JSON/MD results
├── data/
│   ├── cassettes/               # Prompt-fingerprinted real model recordings (refund_desk_v1.json, math_crew_v1.json)
│   ├── seed/                    # Curated synthetic snapshots (75-order tau-bench retail, GSM8K v1)
│   └── raw/                     # Read-only upstream reference datasets
├── docs/
│   ├── adr/                     # 16 Architecture Decision Records (adr-001 to adr-016)
│   ├── assets/                  # README visual assets: system-architecture.svg, animations/, screenshots/
│   ├── diagrams/                # 21 code-generated architecture, ER, sequence, and behaviour diagrams + design pack
│   ├── manuals/                 # Setup manual, tool manual, coding standards, walkthrough, system test catalogue
│   ├── plan/                    # Product strategy, master plan, execution status, requirements traceability
│   └── registers/               # Defect list, deployment record, dependency/licence register, Form 10, Form 13
├── evidence/                    # Append-only screenshots, UAT pilot CSV/summary, live connector logs, test reports
├── deliverables/                # Stage-frozen evaluation bundles (stage-0-proposal through stage-4-fyp2-final)
├── scripts/                     # Architecture check, link/workspace hygiene, cassette drift guard, slide/design-pack builders
├── Dockerfile                   # Multi-stage Node 22 + Python 3.11-slim non-root container image
├── docker-compose.yml           # Single-command local container run with persistent volume
└── render.yaml                  # Render free-tier Blueprint definition
```

<details>
<summary><strong>Workspace Governance Rules &amp; Key Documentation Links</strong></summary>

1. **One canonical home per artefact:** link, do not copy ([`docs/workspace-guide.md`](docs/workspace-guide.md)).
2. **Immutable frozen areas:** never edit closed `deliverables/`, `references/`, or `data/raw/`.
3. **Move, never delete:** superseded files live in [`archive/`](archive/) (old paths mapped in [`archive/migration-map_2026-10-06.tsv`](archive/migration-map_2026-10-06.tsv)).
4. **Naming rules:** `lowercase-kebab-case`, ISO dates first for dated records (`YYYY-MM-DD_...`), versions only on binary exports (`_v1.0`).
5. **Zero secrets or raw PII in git:** `.env` is ignored; only `.env.example` is committed.

- Product Strategy &amp; Roadmap: [`docs/plan/product-strategy.md`](docs/plan/product-strategy.md)
- Detailed Specification: [`docs/plan/master-plan.md`](docs/plan/master-plan.md) · Status: [`docs/plan/execution-status.md`](docs/plan/execution-status.md)
- Manuals: [`docs/manuals/setup-manual.md`](docs/manuals/setup-manual.md) · [`docs/manuals/tool-manual.md`](docs/manuals/tool-manual.md) · [`docs/manuals/coding-standards.md`](docs/manuals/coding-standards.md)
- Interactive Design Pack (21 generated diagrams): [`docs/diagrams/design-pack.md`](docs/diagrams/design-pack.md)

</details>

---

## Getting Started

Granite runs out of the box in **recorded mode**—replaying saved real `llama3.2:3b` model responses at **$0 cost** with no GPU, API key, or external account required.

### Prerequisites

| Tool | Required Version | Purpose |
|---|---|---|
| **Python** | `3.11+` | Core packages, workflows, FastAPI backend, test suites |
| **Node.js &amp; npm** | `22+` | Web workbench build (`apps/web`), Vitest, Playwright |
| **Git** | Any recent | Cloning the repository |
| **Ollama** | Optional | Live local LLM inference (`ollama pull llama3.2:3b`) |
| **Docker** | Optional | Containerized run via `docker compose up --build` |

### Installation from Source

```bash
# 1. Clone the repository
git clone https://github.com/Shahoud867/Final-Year-Project.git
cd Final-Year-Project

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate                      # macOS / Linux
# .venv\Scripts\Activate.ps1                   # Windows PowerShell

# 3. Install all seven Python packages in editable mode (exact CI command)
python -m pip install --upgrade pip setuptools wheel
pip install -e "packages/granite_core[dev]" \
            -e "packages/granite_connectors[dev]" \
            -e "packages/granite_sdk[dev]" \
            -e "workflows/refund_desk[dev]" \
            -e "workflows/math_crew[dev]" \
            -e "workflows/refund_desk_langgraph[dev]" \
            -e "apps/api[dev]"

# 4. Build the React web workbench
(cd apps/web && npm ci && npm run build)
```

> **Windows Tip:** If your clone sits inside a OneDrive-synced folder, create `.venv` outside OneDrive to avoid file-locking delays during `pip install`.

### Environment Configuration

All settings are configured via environment variables (see [`.env.example`](.env.example) and [`apps/api/granite_api/config.py`](apps/api/granite_api/config.py)). Everything is optional; defaults work offline in `recorded` mode.

| Variable | Default | Description |
|---|---|---|
| `GRANITE_LLM_MODE` | `auto` | `recorded` (offline cassette), `live` (call model), or `auto` (live if Ollama responds, else recorded). |
| `GRANITE_MODEL` | `llama3.2:3b` | Model name sent to Ollama or the OpenAI-compatible endpoint. |
| `GRANITE_OLLAMA_URL` | `http://127.0.0.1:11434` | Local Ollama endpoint (`http://` or `https://` validated at startup). |
| `GRANITE_OPENAI_BASE_URL` | *(empty)* | Hosted OpenAI-compatible `/v1` base URL (must be set together with `GRANITE_OPENAI_API_KEY`). |
| `GRANITE_OPENAI_API_KEY` | *(empty)* | API key for the hosted OpenAI-compatible endpoint. Never commit to git. |
| `GRANITE_DB_URL` | `sqlite:///apps/api/.granite/granite.db` | Any SQLAlchemy 2.0 connection URL. |
| `GRANITE_STATIC_DIR` | *(none)* | Path to built web UI (`../web/dist`) so FastAPI serves the SPA and API from one port. |
| `GRANITE_API_TOKEN` | *(empty)* | When set, every `/api/*` request (except `/api/health`) requires `Authorization: Bearer <token>`. |
| `GRANITE_REDACT` | `true` | Enables Token-Vault PII redaction before persistence (`FR-SEC-01`). |
| `GRANITE_RATE_LIMIT` | `120` | Max state-changing (`POST`/`PUT`/`PATCH`/`DELETE`) requests per minute per client IP (`0` disables). |
| `GRANITE_RECORD` | `0` | Set to `1` in live mode to also append model responses into the cassette file. |
| `GRANITE_CASSETTE` | `data/cassettes/refund_desk_v1.json` | Path to the primary recorded cassette JSON. |
| `GRANITE_EVAL_DIR` | `research/eval/results` | Directory read by the Evaluation dashboard (`GET /api/evaluations`). |
| `GRANITE_CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated allowed CORS origins for UI development. |
| `GRANITE_MAX_WORKERS` | `2` | Worker thread count for `JobRunner`. |
| `GRANITE_LLM_TIMEOUT` | `120` (Ollama) / `30` (hosted) | Per-call timeout in seconds. |
| `GRANITE_PHOENIX_API_KEY` | *(empty)* | Optional bearer key for authenticated Arize Phoenix servers. |
| `GRANITE_LANGFUSE_PUBLIC_KEY` / `GRANITE_LANGFUSE_SECRET_KEY` | *(empty)* | Langfuse project key pair (must set both or neither; never persisted in the DB). |

### Running the Application

**Option A — Recorded Mode (Offline, Zero Cost):**

```bash
# macOS / Linux
cd apps/api
GRANITE_LLM_MODE=recorded GRANITE_STATIC_DIR=../web/dist \
  uvicorn granite_api.main:app_from_env --factory --port 8000
```

```powershell
# Windows PowerShell
cd apps/api
$env:GRANITE_LLM_MODE = "recorded"
$env:GRANITE_STATIC_DIR = "../web/dist"
uvicorn granite_api.main:app_from_env --factory --port 8000
```

Open **http://127.0.0.1:8000** for the web workbench and **http://127.0.0.1:8000/docs** for interactive OpenAPI documentation.

**Option B — Live Mode with Local Ollama:**

```bash
ollama serve &
ollama pull llama3.2:3b

cd apps/api
GRANITE_LLM_MODE=live GRANITE_MODEL=llama3.2:3b GRANITE_STATIC_DIR=../web/dist \
  uvicorn granite_api.main:app_from_env --factory --port 8000
```

**Option C — Frontend Hot-Reload Development:**

Run the API on port `8000` as above, then in a second terminal:

```bash
cd apps/web
npm run dev   # http://localhost:5173 (proxies /api -> http://127.0.0.1:8000)
```

### Running with Docker

A multi-stage [`Dockerfile`](Dockerfile) builds the React bundle on `node:22-slim` and installs all Python packages into a non-root `python:3.11-slim` runtime image with a `/api/health` `HEALTHCHECK`:

```bash
docker compose up --build
# Open http://localhost:8000 (SQLite persisted in Docker volume granite-data:/data)
```

To use your host's Ollama instance from inside Docker:

```bash
GRANITE_LLM_MODE=live GRANITE_OLLAMA_URL=http://host.docker.internal:11434 docker compose up
```

### Verifying the Installation

Run the end-to-end smoke test script against your running instance:

```bash
bash scripts/smoke-test.sh http://127.0.0.1:8000
```

Expected final output:

```text
OK: run run_<12-hex> completed with finding fnd_<12-hex> hypothesized
```

---

## Usage Guide and Integrations

### Web Workbench Workflow

1. **Launch a Run (`New run`)**: Choose **Refund Desk**, **Refund Desk on LangGraph**, or **Math Crew**, pick an example task, and optionally inject a silent fault (`stale_price`, `dropped_item`, `handoff_drift`, `wrong_operator`, or `calculator_drift`).
2. **Inspect the Trace (`Runs → Run Detail`)**: Examine the declared data-flow graph, step inputs/outputs, and failed AST checks (`CHK-OUT-*`, `CT-*`).
3. **Prove the Cause (`Inbox → Case File`)**: Review the deterministic suspect ranking, then press **Investigate** to run budgeted VR-1 / VR-1/RX controlled replays (`N=5` intervention vs `M=2` control).
4. **Recover, Review &amp; Export**: Record a named review decision (`Accept`, `Reject`, `Resolve`, `Won't fix`) to reach **`V3`**, click **Open the recovered run** to execute and save the patched trace, and download **Markdown / JSON / PDF** reports or a runnable **`pytest` regression ZIP**.
5. **Author Custom Checks (`Checks`)**: Edit or add checks in the AST Check DSL, test them live via **Dry-run** against any stored run, and save append-only check versions.

### Instrumenting Custom Agents with Granite SDK

Record canonical `Granite Trace v1` documents from any Python workflow with `granite_sdk.Tracer` and ship them straight to Granite's `POST /api/imports` endpoint:

```python
from granite_sdk import Tracer, send

tracer = Tracer("support_bot", {"question": "What is my refund total?"})

with tracer.step("s1", agent="Planner", kind="llm", reads=["task.question"]) as st:
    st.outputs = {"plan": "lookup_order_and_sum"}

with tracer.step("s2", agent="Writer", kind="llm", reads=["s1.plan"]) as st:
    st.outputs = {"answer": "Your refund is $42.50."}

result = send(
    tracer.trace(),
    base_url="http://127.0.0.1:8000",
    checks=[{
        "id": "CHK-OUT-1",
        "name": "Answer includes positive amount",
        "type": "assert",
        "scope": "outcome",
        "step": "s2",
        "severity": "high",
        "expression": "number_in(s2.answer) > 0",
    }],
)
print(result["run_id"], result["findings"])
```

For **LangGraph** workflows (`packages/granite_sdk/granite_sdk/langgraph.py`), use `trace_graph(compiled_graph, task_input, ...)`, `workflow_from_graph(...)` for controlled VR-1 replay, or `fork_replay(graph, config, after_node, patch)` for LangGraph checkpoint time-travel.

### Connecting Arize Phoenix and Langfuse

1. **Arize Phoenix (REST v1 — verified live against Phoenix `21.0.0`)**:
   ```bash
   python -m venv ~/venvs/phoenix && ~/venvs/phoenix/bin/pip install "arize-phoenix==21.0.0"
   PYTHONUTF8=1 ~/venvs/phoenix/bin/phoenix serve           # http://localhost:6006
   python scripts/check_connectors_live.py --phoenix http://localhost:6006
   ```
   Add the project under **Connections** in Granite to import spans, investigate findings, and write `granite.verdict` annotations directly back onto the originating span in Phoenix.
2. **Langfuse Cloud v4 (OTLP/HTTP + v2 Observations + v3 Scores — verified live against `v4.86.0`)**:
   Export `GRANITE_LANGFUSE_PUBLIC_KEY` and `GRANITE_LANGFUSE_SECRET_KEY` in Granite's server environment (keys are never persisted to the database), register the connection in **Connections**, and verify with:
   ```bash
   python scripts/check_connectors_live.py --langfuse https://cloud.langfuse.com
   ```

---

## API Documentation

The FastAPI server exposes **39 endpoints** under `/api` (plus auto-generated Swagger UI at `/docs` and OpenAPI JSON at `/openapi.json`).

- **Authentication:** Optional single-token bearer auth (`Authorization: Bearer <GRANITE_API_TOKEN>`) using constant-time byte comparison (`secrets.compare_digest`). `GET /api/health` is always public.
- **Error Format:** RFC 7807 `application/problem+json` with `X-Request-ID` correlation headers (`401`, `404`, `409` illegal transition, `411` chunked transfer rejected, `413` body > `256 KB` or `4 MB` for `/api/imports`, `422` schema validation, `429` rate limit with `Retry-After: 30`).
- **Async Pattern:** Long-running operations return `202 Accepted` with `{ "job_id": "job_...", ... }` for polling via `GET /api/jobs/{job_id}`.

| Category | Method &amp; Endpoint | Status | Purpose |
|---|---|---|---|
| **System** | `GET /api/health` | `200` | Server/DB liveness, LLM mode, cached model probe, auth flag |
| | `POST /api/settings/test-llm` | `200` | Probe active model or confirm recorded mode |
| | `GET /api/jobs/{job_id}` | `200` | Poll background job status &amp; progress counters |
| **Workflows &amp; Runs** | `GET /api/workflows` | `200` | List runnable workflows, steps, checks, and fault operators |
| | `GET /api/workflows/{key}/examples` | `200` | Ready-to-run seed tasks for a workflow |
| | `POST /api/runs` | `202` | Execute a workflow run (optional fault, seed, mode) |
| | `GET /api/runs` | `200` | Paginated runs (`status`, `fault`, `q`, `limit`, `offset`) |
| | `GET /api/runs/{run_id}` | `200` | Full run detail, canonical trace, checks, findings, fault ground truth |
| | `GET /api/runs/{run_id}/graph` | `200` | Data-flow graph (`nodes`, `edges`, per-step check status) |
| | `POST /api/imports` | `201` | Import Granite Trace v1 JSON or Who&amp;When ICML 2025 log |
| **Checks (F3)** | `GET /api/workflows/{key}/checks` | `200` | Active versioned checks, steps, and `truth.*` functions |
| | `GET /api/workflows/{key}/checks/{check_id}/versions` | `200` | Full append-only version history for a check |
| | `POST /api/workflows/{key}/checks` | `201` | Save a validated check as a new version |
| | `POST /api/workflows/{key}/checks/dry-run` | `200` | Preview an unsaved check on a stored run |
| **Findings &amp; Reports** | `GET /api/findings` | `200` | Filtered triage queue (`status`, `severity`, `level`, `run_id`, `q`, date range) |
| | `GET /api/findings/summary` | `200` | Finding counts grouped by lifecycle status |
| | `GET /api/findings/{finding_id}` | `200` | Complete Case File (hypotheses, experiments, reviews, evidence, `allowed_actions`) |
| | `GET /api/findings/{finding_id}/report?format=md\|json\|pdf` | `200` | Export investigation report as Markdown, hashed JSON, or ReportLab PDF |
| | `GET /api/findings/{finding_id}/regression` | `200` | Download confirmed-finding regression bundle (`case.json`, `pytest` test, `README`) |
| | `POST /api/findings/{finding_id}/reviews` | `201` | Record named human decision (`accept`, `reject`, `resolve`, `wont_fix`, `request_info`) |
| | `GET /api/evidence/{evidence_id}` | `200` | Retrieve evidence payload with live `hash_valid` SHA-256 verification |
| **Verification &amp; Recovery** | `POST /api/hypotheses/{hypothesis_id}/experiments` | `202` | Run VR-1 / VR-1/RX experiment (`n=1..10`, `m=0..5`, optional `suggestion`) |
| | `GET /api/experiments/{experiment_id}` | `200` | Experiment summary, Wilson 95% CI, verdict, and individual replay rows |
| | `POST /api/hypotheses/{hypothesis_id}/suggestions` | `200` | Optional LLM atomic-field fix suggestion (`F15`, verified via VR-1) |
| | `POST /api/findings/{finding_id}/investigations` | `202` | Auto-verify ranked suspects in order within a replay `budget` (`1..60`) |
| | `GET /api/investigations/{investigation_id}` | `200` | Investigation attempt log and confirmed step |
| | `POST /api/findings/{finding_id}/recovery` | `201` | Execute and persist idempotent recovered run (`F16`) |
| **Fault Lab &amp; Evaluation** | `POST /api/batches` | `202` | Launch multi-fault + clean control batch (`faults`, `task_ids`) |
| | `GET /api/batches` · `GET /api/batches/{batch_id}` | `200` | List batches or inspect per-condition detection metrics |
| | `GET /api/evaluations` · `GET /api/evaluations/{evaluation_id}` | `200` | Read-only pre-registered benchmark JSON results |
| **Observability Integrations** | `GET /api/connections` · `POST /api/connections` | `200` / `201` | List or register Arize Phoenix / Langfuse projects |
| | `POST /api/connections/{connection_id}/test` | `200` | Verify platform connectivity and credentials |
| | `POST /api/connections/{connection_id}/import` | `200` | Import newest traces (`limit=1..50`), check, and open findings |
| | `POST /api/runs/{run_id}/export` · `GET /api/runs/{run_id}/links` | `200` | Export run spans or inspect external trace/span links |
| | `POST /api/findings/{finding_id}/writeback` | `200` | Write confirmed verdict back as Phoenix annotation or Langfuse score |

<details>
<summary><strong>Example Requests &amp; Responses (cURL + JSON)</strong></summary>

#### 1. Start a Faulty Refund Desk Run (`POST /api/runs`)

```bash
curl -s -X POST http://127.0.0.1:8000/api/runs \
  -H "Content-Type: application/json" \
  -d '{
    "workflow": "refund_desk",
    "task_input": {
      "message": "Please return the Luggage Set and the Pet Bed from order #W1023987.",
      "email": "noah.brown7922@example.com",
      "order_id": "#W1023987"
    },
    "fault": "stale_price",
    "seed": 1,
    "mode": "recorded"
  }'
```

```json
{
  "job_id": "job_8a4b2c1d9e0f",
  "run_id": "run_2ccda147ccbb",
  "experiment_id": null,
  "investigation_id": null,
  "batch_id": null
}
```

#### 2. Trigger Budgeted VR-1 Investigation (`POST /api/findings/{finding_id}/investigations`)

```bash
curl -s -X POST http://127.0.0.1:8000/api/findings/fnd_1689390febd7/investigations \
  -H "Content-Type: application/json" \
  -d '{"n": 5, "m": 2, "budget": 21, "mode": "recorded"}'
```

#### 3. Record Human Review Decision (`POST /api/findings/{finding_id}/reviews`)

```bash
curl -s -X POST http://127.0.0.1:8000/api/findings/fnd_1689390febd7/reviews \
  -H "Content-Type: application/json" \
  -d '{
    "decision": "accept",
    "comment": "Confirmed stale price at s2 Order Lookup (5/5 patched, 0/2 controls).",
    "reviewer": "Shahoud Shahid"
  }'
```

</details>

---

## Database Architecture

Persistence uses **SQLAlchemy 2.0** ([`apps/api/granite_api/models.py`](apps/api/granite_api/models.py)) with **20 relational tables**:

- **Single Canonical Trace:** Each run stores its canonical `TraceV1` JSON once (`runs.trace`) plus its `trace_sha256`; DAG steps and edges are derived on read so hashing and replay never diverge.
- **Append-Only Integrity Tables:** `evidence` (SHA-256 hashed payloads), `audit_log` (actor/action timeline), and `check_versions` expose no update endpoints.
- **Isolated Privacy Vault:** `redaction_vault` maps stable tokens (`<EMAIL_1>`, `<CNIC_1>`, `<CARD_1>`, `<PHONE_1>`) back to originals strictly for internal replay restoration and is **never** serialized by any API route.

<details>
<summary><strong>Entity-Relationship Diagram (Core Tables of the 20-Table Schema)</strong></summary>

```mermaid
erDiagram
    projects ||--o{ runs : owns
    runs ||--o| fault_injections : ground_truth
    runs ||--o| redaction_vault : isolates_pii
    runs ||--o| run_checks : import_checks
    runs ||--o{ check_results : produces
    runs ||--o{ findings : opens
    findings ||--o{ hypotheses : ranks
    findings ||--o{ reviews : records
    findings ||--o{ investigations : orchestrates
    findings ||--o| recovered_runs : recovers_to
    hypotheses ||--o{ experiments : verifies
    experiments ||--o{ replays : executes
    batches ||--o{ batch_runs : groups
    runs ||--o{ batch_runs : belongs_to
    connections ||--o{ trace_links : syncs
    runs ||--o{ trace_links : links
```

*Auxiliary standalone tables also in `models.py`: `evidence` (append-only SHA-256 ledger linked by `run_id`/`finding_id`), `jobs` (background progress), `check_versions` (append-only Check Editor history), and `audit_log`.*

</details>

---

## Testing and Quality Gates

Every push and pull request executes **5 parallel GitHub Actions CI jobs** ([`.github/workflows/ci.yml`](.github/workflows/ci.yml))—Python lint/types/tests/security, Web lint/types/tests/build, Playwright real-browser E2E + contrast, Gitleaks secret scan, and Docker container build + black-box system test:

| Suite / Gate | Verified CI Result (Run `48054902490`, 2026-12-08) | Scope &amp; Coverage |
|---|---|---|
| `packages/granite_core` | **258 passed** | **93.08%** line coverage (`>=90%` gate) · Hypothesis property tests |
| `packages/granite_connectors` | **31 passed** | **92.74%** line coverage (`>=90%` gate) · Phoenix, Langfuse OTLP/v2, Who&amp;When |
| `workflows/refund_desk` | **61 passed** | Steps, checks, 3 deterministic faults, tau-bench store |
| `workflows/math_crew` | **9 passed** | Steps, checks, GSM8K store, 3 faults |
| `packages/granite_sdk` | **7 passed** | `Tracer`, `trace_graph`, `workflow_from_graph`, `fork_replay` |
| `workflows/refund_desk_langgraph` | **3 passed** | LangGraph graph execution &amp; parity |
| `apps/api` | **129 passed** | **96.05%** line coverage (`>=90%` gate) · journeys, auth, rate limit, PDF, vault |
| `tests/system` | **23 passed, 1 skipped** (Python job) · **20 passed, 4 skipped** (Container) | Black-box HTTP tests against live server &amp; Docker image |
| `apps/web` (Vitest + `axe-core`) | **148 passed** (17 files) | Component behavior, forms, WCAG accessibility assertions |
| `apps/web/e2e` (Playwright) | **2 passed** | Full browser journey at desktop &amp; phone (`390px`) widths + real-browser contrast |
| **Static, Security &amp; Hygiene** | **All Clean (0 violations)** | `ruff`, `mypy --strict` (7 packages), `bandit -ll`, `pip-audit`, `eslint`, `tsc`, `npm audit --audit-level=high`, `gitleaks`, `check_architecture.py` (41 files), `check_cassette_prompts.py`, `check_workspace.py`, `check_links.py` (1,204 links), schema/design-pack/traceability `--check` |

<details>
<summary><strong>Run All Local Quality Gates</strong></summary>

```bash
# Python static analysis & strict typing
ruff check packages/granite_core packages/granite_connectors packages/granite_sdk \
  workflows/refund_desk workflows/math_crew workflows/refund_desk_langgraph apps/api scripts tests
(cd packages/granite_core && mypy granite_core && pytest --cov=granite_core --cov-fail-under=90)
(cd packages/granite_connectors && mypy granite_connectors && pytest --cov=granite_connectors --cov-fail-under=90)
(cd packages/granite_sdk && mypy granite_sdk && pytest)
(cd workflows/refund_desk && mypy refund_desk && pytest)
(cd workflows/math_crew && mypy math_crew && pytest)
(cd workflows/refund_desk_langgraph && mypy refund_desk_langgraph && pytest)
(cd apps/api && mypy granite_api && pytest --cov=granite_api --cov-fail-under=90)
pytest tests/system

# Web lint, typecheck, unit/axe tests, and Playwright E2E
(cd apps/web && npm run lint && npm run typecheck && npm test && npm run build && npm run e2e)

# Architecture, prompt-drift, generated-artefact, and workspace hygiene gates
python scripts/check_architecture.py
python scripts/check_cassette_prompts.py
python scripts/export_trace_schema.py --check
python scripts/build_design_pack.py --check
python scripts/build_test_docs.py --check
python scripts/check_traceability.py --check
python scripts/check_workspace.py && python scripts/check_links.py
```

</details>

---

## Performance and Evaluation

All evaluation protocols were **pre-registered and SHA-256 hashed before running** (raw JSON + Markdown records live under [`research/eval/results/`](research/eval/results/)).

### Benchmark v1 — Live Model Attribution &amp; Coverage Ablation (`prereg-v3`)

Live `llama3.2:3b` workflow + `qwen2.5:7b` LLM judge across 40 Refund Desk runs (10 clean + 30 injected across `stale_price`, `dropped_item`, `handoff_drift`), evaluated at `100%`, `60%`, and `40%` step-check coverage ([full report](research/eval/results/2026-12-01_benchmark-v1.md)):

| Attribution Method | 100% Step Checks | 60% Step Checks | 40% Step Checks |
|---|---|---|---|
| **Last agent (symptom step)** | `0/30` (0%) | `0/90` (0%) | `0/90` (0%) |
| **Earliest failing check** | `30/30` (100%) | `58/90` (64%) | `40/90` (44%) |
| **Granite provenance rank alone** | `30/30` (100%) | `81/90` (90%) | `74/90` (82%) |
| **Granite + VR-1/RX verification** | **`30/30` (100%)** | **`89/90` (99%)** | **`86/90` (96%, 95% CI 89%–98%)** |

- **Detection:** `30/30` faulty runs detected (`100%`); `1/10` clean runs flagged (a genuine `llama3.2:3b` arithmetic error caught by `CHK-OUT-1`).
- **Verification Precision:** **`191/191` (`100%`, 0 wrong confirmations)** across all coverage levels; upstream innocent-step `VR-1/RX` false confirmations **`0/20` (`0%`)** vs `27/30` (`90%`) confirmed on true origins.
- **LLM Judge Baselines:** `llama3.2:3b` trace-only `10/30` (`33%`); `qwen2.5:7b` trace-only `0/30` (`0%`); `qwen2.5:7b` trace + 40% kept checks `12/30` (`40%`) vs Granite ranking `24/30` (`80%`) on the exact same 30 cells.

### Benchmark v2 — Multi-Workflow &amp; LangGraph Parity (`prereg-v4`)

128 runs across two workflows and two runtimes ([full report](research/eval/results/2026-12-05_benchmark-v2-run3.md)):

| Population | Runs | Detected | Top-1 = Planted Step | Confirmed &amp; Right |
|---|---|---|---|---|
| **A · Refund Desk (Granite runner)** | `40` | `30/30` (100%) | `30/30` (100%) | `28/28` (100%) |
| **B · Refund Desk (LangGraph runtime)** | `40` | `30/30` (100%) | `30/30` (100%) | `28/28` (100%) |
| **C · Math Crew (GSM8K, all 12 tasks)** | `48` (`47` done) | `34/36` (94%) | `24/34` (71%) | `4/4` (100%) |
| **Runtime Parity (`E12`, A vs B)** | **`40/40`** | **Identical run-for-run** (final output, finding, top-1, and confirmed step) | — | — |

> **Honest Caveat on Math Crew:** `llama3.2:3b` failed `11/12` clean GSM8K problems naturally, so most Math Crew runs contained both a natural Planner mistake and the planted fault—leaving only 4 runs with a single isolated planted fault (where Granite scored `3/3` detected, `3/3` top-1, `3/3` confirmed).

### Latency &amp; Usability Measurements

| Benchmark | Target | Measured Result | Source |
|---|---|---|---|
| **NFR-01** (Checks + Attribution, 50-step trace, 11 checks, 200 reps) | `p95 <= 2.0 s` | **`p50 = 1.45 ms`, `p95 = 2.94 ms`, `max = 4.3 ms`** | [`2026-12-05_nfr-measurements-run2.md`](research/eval/results/2026-12-05_nfr-measurements-run2.md) |
| **NFR-02** (VR-1 overhead, `N=5, M=2`, recorded mode, 10 runs) | `< 3 min` hosted | **`p50 = 0.125 s`, `max = 0.374 s`** *(Granite overhead only; hosted LLM latency not yet timed)* | [`2026-12-05_nfr-measurements-run2.md`](research/eval/results/2026-12-05_nfr-measurements-run2.md) |
| **Usability Pilot** (`n = 3` outside BS(DS) students, 5 tasks) | `>= 80%` unaided, SUS `>= 68` | **`14/15` (93%) unaided**, `T3` `2/3` unaided, **Mean SUS `72.5`** (`75.0`, `62.5`, `80.0`) | [`2026-12-05_usability-check-summary.md`](evidence/uat/2026-12-05_usability-check-summary.md) |

---

## Deployment Guide

Granite deploys continuously to **[https://granite-demo.onrender.com](https://granite-demo.onrender.com)** via [`.github/workflows/cd.yml`](.github/workflows/cd.yml) and [`render.yaml`](render.yaml):

1. **Trigger:** Runs automatically on `main` **only after** all 5 CI jobs pass (`workflow_run`), or on version tags `v*` to publish a GitHub Release.
2. **Build &amp; Smoke-Test:** Builds the exact Docker image (`GRANITE_BUILD_SHA` embedded in the UI sidebar), runs `scripts/smoke-test.sh` against the container, and pushes to GitHub Container Registry (`ghcr.io/shahoud867/final-year-project`).
3. **Deploy &amp; Verify:** Calls Render's deploy hook (`RENDER_DEPLOY_HOOK_URL`), polls `GRANITE_DEMO_URL/api/health`, and smoke-tests the live public service.

> **Free-Tier Notice:** The public Render demo runs in `recorded` mode at `$0` cost. Free instances sleep after 15 minutes of inactivity (~50–60s cold start) and reset their temporary SQLite disk on restart or redeploy. Full deployment history: [`docs/registers/deployment-record.md`](docs/registers/deployment-record.md).

---

## Security and Privacy

| Control | Implementation | Verification |
|---|---|---|
| **Expression Sandboxing** | AST node whitelist (`dsl.py`); zero `eval()`/`exec()`, blocked dunders, bounded depth &amp; length. | Unit + Hypothesis hostile-input fuzzing in `packages/granite_core/tests/test_dsl.py`. |
| **PII Token-Vault Redaction** | Redacts emails, Pakistani CNICs, 13–19 digit card runs, and phone numbers into `<TYPE_N>` tokens before DB writes (`FR-SEC-01`); allow-lists `#W…` order IDs and Granite IDs; originals live solely in `redaction_vault`. | `test_redaction.py`, API privacy tests (`GRANITE_REDACT=true` default). |
| **Tamper-Evident Evidence** | Canonical-JSON `SHA-256` stored on every `evidence` row; `GET /api/evidence/{evidence_id}` recomputes and reports `hash_valid`. | Tamper detection tests in `granite_core` and `apps/api`. |
| **HTTP Hardening** | Strict CSP, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `256 KB`/`4 MB` body limits (`413`), chunked transfer refusal (`411`), per-IP rate limiting (`429`), constant-time Bearer token auth (`401`). | `apps/api/tests/test_platform.py`, `tests/system/test_system.py`. |
| **Secret Isolation &amp; Scans** | Connector API keys (`GRANITE_PHOENIX_API_KEY`, `GRANITE_LANGFUSE_*`) stay strictly in env vars, never stored in SQLite. CI runs `bandit -ll`, `pip-audit`, `npm audit --audit-level=high`, and `gitleaks`. | Enforced on every push in `.github/workflows/ci.yml`. |

*Known security limits:* single-token auth only (no multi-user RBAC/OAuth yet) and in-memory per-process rate limiting (`D-11`). Use synthetic data only when calling external hosted LLM providers.

---

## Troubleshooting and Known Limitations

### Common Troubleshooting

| Symptom | Cause &amp; Fix |
|---|---|
| `this exact request was never recorded` | Recorded mode only serves the 12 pinned example tasks per workflow and exact prompt fingerprints. Pick an example task, switch `GRANITE_LLM_MODE=live`, or re-record via `python scripts/record_cassettes.py`. |
| `model endpoint unreachable or too slow` | Ollama is stopped or `llama3.2:3b` is not pulled. Run `ollama serve` and `ollama pull llama3.2:3b`, then click **Test model** in the top bar. |
| `ModuleNotFoundError: granite_core` | Packages were not installed in the active virtual environment; re-run the editable `pip install -e ...` command from [Installation from Source](#installation-from-source). |
| `401 Unauthorized` on API calls | `GRANITE_API_TOKEN` is configured on the server; enter the token in the UI header or send `Authorization: Bearer <token>`. |

### Documented Limitations (from [`docs/registers/defect-list.md`](docs/registers/defect-list.md))

- **Masked Downstream Dual-Faults (`D-19`):** A single-step VR-1 intervention can be refuted if a second independent fault exists downstream (e.g., `llama3.2:3b` mis-adding large floats on `#W1326557` even after `s2` is fixed). Multi-step interventions require a future rule version (`VR-2`).
- **Database Migrations (`D-08`):** Tables are created via `Base.metadata.create_all()`; PostgreSQL integration tests and Alembic migrations are scheduled for FYP-2.
- **Imported Non-Runnable Traces:** Traces imported via `POST /api/imports` for external workflows (e.g., Who&amp;When logs) are checked and provenance-ranked (`V1`), but cannot be counterfactually replayed without a runnable workflow or LangGraph adapter.
- **Small Evaluation Sample on Usability:** The usability pilot covers `n = 3` participants; full UAT (`5–8` external users) is planned for FYP-2.

---

## Roadmap

Tracked against [`docs/plan/product-strategy.md`](docs/plan/product-strategy.md):

- [x] **Stage 1 · FYP-1 Mid (`v0.1.0-mid1`)** — Vertical slice on Refund Desk, AST Check DSL, provenance ranking, VR-1 replays, SHA-256 evidence, CI/CD &amp; Render deployment.
- [x] **Stage 2 · FYP-1 Final (`v0.2.0`)** — Check-derived interventions (`ADR-011`), VR-1/RX re-execution test (`ADR-013`), Token-Vault PII redaction (`ADR-014`), versioned Check Editor (`ADR-015`), LangGraph SDK &amp; parity workflow (`ADR-016`), Math Crew (GSM8K), Arize Phoenix &amp; Langfuse Cloud v4 live connectors, PDF &amp; `pytest` exports, pre-registered Benchmarks v1 &amp; v2, usability pilot.
- [ ] **Stage 3 · FYP-2 Mid** — Hosted PostgreSQL (Neon) + Alembic migrations (`D-08`); GitHub OAuth reviewer identity; external-oracle Retail Agent on 30+ `tau-bench` tasks (`RQ3`); stakeholder interviews.
- [ ] **Stage 4 · FYP-2 Final (`v1.0.0`)** — Who&amp;When Pro boundary study (`RQ4`); `granite-verify` GitHub Action for CI regression gates; extended UAT (`5–8` external developers); standalone OTLP GenAI receiver; handover package.

---

## Contributing and Development Guidelines

Full workflow rules are documented in [`.github/CONTRIBUTING.md`](.github/CONTRIBUTING.md) and [`docs/manuals/coding-standards.md`](docs/manuals/coding-standards.md):

1. **Branching:** Never push directly to `main`. Open a small focused branch (`feat/<area>-<topic>`, `fix/<issue>-<topic>`, `docs/<topic>`, `chore/<topic>`).
2. **Conventional Commits:** Imperative subject under 72 characters (e.g., `feat(verify): add control replays`, `fix(api): cache model probe`).
3. **Pull Requests &amp; Reviews:** Complete [`.github/pull_request_template.md`](.github/pull_request_template.md), ensure all 5 CI jobs pass, obtain peer review, and squash-merge.
4. **Code Style:** Python enforces `ruff` (`E, F, I, B, C90, UP, N, D10x`, max complexity `12`) and `mypy --strict`; TypeScript enforces `eslint` and `tsc --noEmit`.

---

## License

**No open-source license has been adopted for Granite yet** (there is currently no root `LICENSE` file; all rights are reserved by the project authors until a license is selected before public release).

Third-party dependency and dataset licenses—including MIT-licensed `tau-bench` retail seed data (`data/seed/taubench_retail_v1/LICENSE.txt`), `pydantic`, `fastapi`, `sqlalchemy`, `react`, `langgraph`, and model terms for `llama3.2:3b` and `qwen2.5:7b`—are audited in [`docs/registers/dependency-licence-register.md`](docs/registers/dependency-licence-register.md).

---

## Acknowledgements and Team

**Granite (F26-060)** is developed as a BS Final Year Project (2026–27) at the **National University of Computer and Emerging Sciences (FAST-NUCES), Islamabad**.

| Role | Name | Roll No. / Affiliation |
|---|---|---|
| **Developer** | **Shahoud Shahid** | `23i-2515` · [@Shahoud867](https://github.com/Shahoud867) |
| **Developer** | **Muhammad Noor Ul Haq** | `23i-2520` · [@MuhammadNoor7](https://github.com/MuhammadNoor7) |
| **Developer** | **Saif Shahzad** | `23i-2634` · [@Saif1Shahzad](https://github.com/Saif1Shahzad) |
| **Supervisor** | **Dr. Adil Majeed** | Department of Computer Science / Data Science, FAST-NUCES Islamabad |

**Upstream Research &amp; Open-Source Projects:** [tau-bench](https://github.com/sierra-research/tau-bench) (Sierra), GSM8K, Who&amp;When (ICML 2025), [Arize Phoenix](https://github.com/Arize-ai/phoenix), [Langfuse](https://github.com/langfuse/langfuse), [LangGraph](https://github.com/langchain-ai/langgraph), and [Ollama](https://ollama.com).

**Issues &amp; Support:** Open a report via [GitHub Issues](https://github.com/Shahoud867/Final-Year-Project/issues) or inspect the live demo at [https://granite-demo.onrender.com](https://granite-demo.onrender.com).
