# CAUSAL — AI-Powered Software Failure Intelligence Engine

> **Don't just fix the error. Discover why it happened.**

**Creator:** Pala Venkata Ramana  
**License:** MIT  
**Current Stage:** Phase 0 Complete (Architecture & Planning Baseline) — Phase 1 MVP Next

---

## Overview

**CAUSAL** is an open-source, local-first software debugging, observability, and root cause analysis platform built to bridge runtime telemetry (errors, logs, distributed spans) with static application architecture, evidence-backed failure propagation, and human-gated, test-verified code repair.

Unlike cloud-only AI error tools or heavy enterprise observability clusters, CAUSAL is designed to run cleanly on a standard developer laptop (16 GB RAM, CPU-only) with deterministic rule-based analysis and optional offline LLM reasoning via Ollama.

---

## Core Design Principles

- **Epistemic Honesty:** Explicitly separates confirmed runtime/AST facts from AI-generated hypotheses.
- **Human-Gated Repairs:** Never modifies source files, applies patches, or pushes to GitHub without explicit developer approval.
- **Local-First Privacy:** Redacts secrets before persistence, defaults to SQLite WAL + offline analysis, and never sends private code to external AI APIs without explicit opt-in.
- **Untrusted Input Isolation:** Treats telemetry payloads, logs, imported repos, and LLM outputs as untrusted data.

---

## Project Documentation (Phase 0)

- [REQUIREMENTS.md](REQUIREMENTS.md) — Functional/non-functional specifications, feasibility audit, and MVP scope
- [ARCHITECTURE.md](ARCHITECTURE.md) — System pipeline, competitive comparison, data model, API contracts, and security boundaries
- [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md) — Phases 0 through 6 with milestones and exit gates
- [MASTER_CHECKLIST.md](MASTER_CHECKLIST.md) — Verification-gated implementation checklist
- [DECISIONS.md](DECISIONS.md) — Architecture Decision Records (ADRs)
- [APPROVALS.md](APPROVALS.md) — Owner governance & sign-off log
- [PROGRESS.md](PROGRESS.md) — Milestone progress log
- [KNOWN_ISSUES.md](KNOWN_ISSUES.md) — Verified environment constraints and open technical risks

---

## Roadmap Snapshot

1. **Phase 0 (Done):** Research, host inspection, feasibility audit, architecture & governance docs
2. **Phase 1 (Next):** Functional MVP — FastAPI + SQLite WAL core, secret redactor, incident grouping, rule-based RCA, failing demo app, initial dashboard, and `pytest` suite
3. **Phase 2:** Ollama (`qwen2.5-coder`) + structured LLM RCA & repair suggestions
4. **Phase 3:** 2D/3D dependency visualization, failure propagation graph, trace-based execution timeline, Failure Simulation Lab
5. **Phase 4:** IDE-style AI Repair Studio, `.patch` export, isolated test verification, rollback
6. **Phase 5:** Python SDK, optional GitHub integration, report exports, plugin architecture
7. **Phase 6:** Security audit, verified benchmarks, Playwright E2E, Dockerfiles, and public v1.0 release
