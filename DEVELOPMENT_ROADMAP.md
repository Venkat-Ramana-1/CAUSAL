# CAUSAL — Development Roadmap

**Project Name:** CAUSAL  
**Creator:** Pala Venkata Ramana  
**Document Version:** 0.1.0 (Phase 0 Baseline)  

---

## Phase Overview

```mermaid
flowchart LR
    P0["Phase 0: Research & Architecture"] --> P1["Phase 1: Functional MVP"]
    P1 --> P2["Phase 2: AI Intelligence"]
    P2 --> P3["Phase 3: Visual Intelligence"]
    P3 --> P4["Phase 4: Automated Repair"]
    P4 --> P5["Phase 5: Developer Ecosystem"]
    P5 --> P6["Phase 6: OSS Release"]
```

---

## Phase 0 — Research and Planning *(Current Phase)*
- **Objective:** Inspect environment, benchmark competing tools, validate feasibility, define minimal MVP, and establish architecture & governance documents.
- **Deliverables:** `REQUIREMENTS.md`, `ARCHITECTURE.md`, `DEVELOPMENT_ROADMAP.md`, `MASTER_CHECKLIST.md`, `DECISIONS.md`, `APPROVALS.md`, `PROGRESS.md`, `KNOWN_ISSUES.md`.
- **Exit Gate:** Owner reviews Phase 0 findings and signs off on `APPROVALS.md` items (workspace path, missing tool installs, MVP scope, license).

---

## Phase 1 — Functional MVP *(Smallest End-to-End Value)*
- **Goal:** Prove CAUSAL's core debugging loop end-to-end with real collected data and zero mocked results.
- **Scope:**
  - Backend foundation (`FastAPI`, `SQLAlchemy 2.0`, `SQLite WAL`, `Pydantic v2`, secret redactor, path jail).
  - Project management API + scoped ingestion keys.
  - Telemetry collector (`POST /api/v1/telemetry/events`) + error classification + incident grouping/fingerprinting.
  - Deterministic **Rule-Based RCA Engine** reading stack frames and local source files safely to separate confirmed findings from hypotheses.
  - Intentionally failing **Signature Demo Application** (`examples/demo_orders_app`) producing genuine SQLite/API errors.
  - Initial Dashboard (Overview, Projects, Live Monitor, Error Explorer, Root Cause Analysis, Settings) — requires Node.js approval/install.
  - Automated `pytest` integration suite verifying real failure capture and RCA output.
- **Exit Gate:** Demo failure ingested -> incident grouped -> source line identified -> rule-based RCA generated -> UI & tests passing.

---

## Phase 2 — AI Intelligence
- **Goal:** Add modular LLM reasoning on top of Phase 1's deterministic evidence foundation.
- **Scope:**
  - `AIProvider` interface (`rule_based`, `ollama`, `openai_compatible`, optional cloud with consent gate).
  - Ollama integration tuned for CPU-only 16 GB RAM (`qwen2.5-coder:3b` / `1.5b` default, automatic model detection).
  - Structured JSON schema enforcement with Pydantic validation and automatic fallback to `rule_based`.
  - Source-code context retrieval (AST function extraction around stack frames) + confidence scoring + alternative hypotheses.
  - Repair suggestion generation (explanation + candidate fix diff preview, read-only).

---

## Phase 3 — Visual Intelligence & Time Travel
- **Goal:** Enable architectural debugging, failure propagation analysis, and execution timeline replay.
- **Scope:**
  - Python AST static analyzer + runtime telemetry edge merger.
  - **2D Dependency Graph** via React Flow (lightweight default mode).
  - **3D Dependency Universe** via lazy-loaded Three.js (search, filter, failed/affected node highlighting, performance caps).
  - **Failure Propagation Engine** distinguishing causal trace paths from temporal correlation.
  - **Time Travel Execution Timeline** (Play, Pause, Next/Prev, Scrubber, Speed, Filters) using trace spans and sanitized snapshots.
  - Live WebSocket event streaming + **Failure Simulation Laboratory** (isolated local targets only).

---

## Phase 4 — Human-Gated Automated Repair & Verification
- **Goal:** Safely generate, preview, test-verify, apply, and revert code fixes.
- **Scope:**
  - IDE-style **AI Repair Studio** with file explorer, Monaco side-by-side diff viewer, error/explanation panels, and approval controls.
  - Patch export (`.patch` unified diff) + optional Git repair branch creation (`causal/fix-<id>`).
  - **Isolated Verification Runner:** copies/worktrees project into temporary sandbox -> syntax check -> startup check -> runs `pytest`/configured tests -> compares before/after failures -> sets `verified` / `partially_verified` / `failed` / `untested`.
  - Full audit log and one-click revert.

---

## Phase 5 — Developer Ecosystem & Integrations
- **Goal:** Expand CAUSAL into real developer workflows beyond standalone FastAPI/Python apps.
- **Scope:**
  - Publishable Python SDK (`causal-sdk`) with FastAPI and Flask adapters + sample integrations.
  - Optional GitHub Integration (repo structure import, commit-to-incident correlation, CI workflow failure analysis, draft issue/PR generation behind approval gate).
  - Report export engine (Markdown, JSON, HTML incident summaries).
  - Extension/plugin architecture + initial Node.js SDK + VS Code extension foundation.

---

## Phase 6 — Production Hardening & Open-Source Release
- **Goal:** Prepare CAUSAL for public GitHub release by Pala Venkata Ramana.
- **Scope:**
  - Full security audit (redaction, traversal, rate limits, prompt-injection tests, dependency vulnerability scan).
  - Verified performance benchmarking script on the target i7-10610U / 16 GB RAM laptop (real measured results only).
  - Playwright E2E tests across critical flows including the 14-step Signature Demo.
  - Dockerfiles & `docker-compose.yml` (including optional PostgreSQL profile).
  - Custom SVG logo, banner, real screenshots, recorded demo GIF/video, `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE` (MIT), GitHub Actions CI, issue/PR templates.
  - GitHub release & repository upload (only upon explicit owner approval).
