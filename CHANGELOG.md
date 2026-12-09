# Changelog

All notable changes to **CAUSAL** will be documented in this file.

## [0.1.0] - 2026-12-10 (Phase 0 + Phase 1 Functional MVP)

### Added
- **Phase 0 Architecture & Governance:** `REQUIREMENTS.md`, `ARCHITECTURE.md`, `DEVELOPMENT_ROADMAP.md`, `MASTER_CHECKLIST.md`, `DECISIONS.md`, `APPROVALS.md`, `PROGRESS.md`, `KNOWN_ISSUES.md`, `LICENSE` (MIT).
- **Backend Core (`backend/app/`):**
  - Async FastAPI service with SQLite WAL persistence (`Project`, `Incident`, `TelemetryEvent`, `RootCauseReport`, `AuditLog`).
  - Security pipeline: deterministic secret redaction (`redactor.py`), canonical workspace path jail (`path_jail.py`), SHA-256 project API keys (`keys.py`), and sliding-window rate limiter (`rate_limit.py`).
  - Error classifier, deterministic incident fingerprinter/deduplicator, `/ws/live` WebSocket broadcaster, and real aggregated `/api/v1/overview` metrics.
  - Rule-based Root Cause Analysis engine separating `confirmed_findings` (telemetry, tracebacks, verified workspace source snippets) from `ai_hypotheses`.
- **Signature Failing Demo App (`examples/demo_orders_app/`):** FastAPI + SQLite Order Service with controllable DB failure modes and real traceback emitter.
- **Frontend Dashboard MVP (`frontend/`):** React 19 + TypeScript + Vite + Tailwind CSS UI with Overview, Projects, Live Monitor, Error Explorer, Root Cause Analysis, Settings, dark/light themes, and Phase 2–5 roadmap previews.
- **Tests:** 8 backend `pytest` unit/integration tests and 2 frontend `vitest` UI tests.
