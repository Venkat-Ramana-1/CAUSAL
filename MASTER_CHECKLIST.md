# CAUSAL — Master Verification Checklist

> **Rule:** Never check `[x]` on any item unless the feature has been implemented, tested, and verified directly via passing checks.

---

## Phase 0 — Research and Planning
- [x] Inspect local workspace and system hardware/OS/runtime tools
- [x] Document missing prerequisites (`Node.js`, `Git`, `gh`, `Ollama`, `Docker`, `psql`)
- [x] Research competing open-source observability and AI debugging platforms
- [x] Evaluate feature feasibility against target laptop constraints (i7-10610U, 16 GB RAM, ~5 GB free)
- [x] Write `REQUIREMENTS.md`
- [x] Write `ARCHITECTURE.md`
- [x] Write `DEVELOPMENT_ROADMAP.md`
- [x] Write `MASTER_CHECKLIST.md`
- [x] Write `DECISIONS.md`
- [x] Write `APPROVALS.md`
- [x] Write `PROGRESS.md`
- [x] Write `KNOWN_ISSUES.md`
- [x] **Owner sign-off on Phase 0 `APPROVALS.md` before starting Phase 1**
- [x] Add initial `LICENSE` (MIT), `.gitignore`, and honest Phase 0 `README.md`

## Phase 1 — Functional MVP
- [x] Initialize Python virtual environment and pinned `requirements.txt`
- [x] Implement core configuration, SQLite WAL engine, and Alembic/schema setup
- [x] Implement security redactor, path traversal jail, and scoped ingestion keys
- [x] Implement Project Management REST API
- [x] Implement Telemetry Collector API + Event Processor + Incident Fingerprinting
- [x] Implement deterministic Rule-Based Root Cause Analysis engine
- [x] Build intentionally failing Signature Demo app (`examples/demo_orders_app`)
- [x] Scaffold React + Vite + TypeScript + Tailwind frontend (after Node.js install)
- [x] Implement MVP Dashboard views (Overview, Projects, Live Monitor, Error Explorer, RCA, Settings)
- [x] Write and pass `pytest` unit & integration tests proving real failure capture and RCA

## Phase 2 — AI Intelligence
- [ ] Define `AIProvider` interface with automatic capability probing and fallback
- [ ] Implement Ollama client (`qwen2.5-coder:3b` / `1.5b` support) and OpenAI-compatible client
- [ ] Enforce Pydantic structured output validation for AI RCA responses
- [ ] Build AST source-code context retriever around stack trace frames
- [ ] Separate `confirmed_findings` vs `ai_hypotheses` cleanly in API & UI
- [ ] Generate candidate repair explanations & read-only diff previews
- [ ] Add unit & mocked-provider tests + live local Ollama test (when installed)

## Phase 3 — Visual Intelligence & Time Travel
- [ ] Build Python AST dependency indexer + runtime span edge builder
- [ ] Implement Failure Propagation Engine (evidence-linked vs temporal correlation)
- [ ] Implement Trace-Based Execution Timeline API (spans + sanitized snapshots)
- [ ] Build Execution Timeline UI (Play, Pause, Step, Seek, Speed, Filter)
- [ ] Build 2D Dependency Graph view (React Flow, search, filters, impact highlight)
- [ ] Build 3D Dependency Universe view (lazy-loaded Three.js, node limits, controls)
- [ ] Implement WebSocket `/ws/live` streaming into Live Monitor
- [ ] Build isolated Failure Simulation Laboratory (DB down, timeout, bad config, latency, exceptions)

## Phase 4 — Automated Repair & Verification
- [ ] Build IDE-style AI Repair Studio (File Explorer, Monaco Diff, Explanation, Controls)
- [ ] Implement patch generation (`.patch` export) and human approval state machine
- [ ] Implement isolated verification runner (syntax check, startup probe, `pytest`, regression diff)
- [ ] Implement optional Git repair branch creation (`causal/fix-*`) and one-click revert
- [ ] Record every approval/apply/revert action in persistent `audit_logs`
- [ ] Pass verification & rollback automated tests

## Phase 5 — Developer Ecosystem
- [ ] Build and test `causal-sdk` Python package + FastAPI and Flask examples
- [ ] Build optional GitHub Integration (repo inspection, commit correlation, failed CI logs, draft issues/PRs)
- [ ] Build Markdown / JSON / HTML Report Exporter & Reports dashboard view
- [ ] Build Extension/Plugin registry & Extensions dashboard view
- [ ] Add Node.js SDK foundations and VS Code extension prototype

## Phase 6 — Production Hardening & Open-Source Release
- [ ] Complete security review (redaction, traversal, rate limits, prompt-injection test suite)
- [ ] Run real benchmarks on target hardware and document verified numbers
- [ ] Complete Playwright E2E test suite (including full 14-step Signature Demo)
- [ ] Configure Dockerfiles, `docker-compose.yml`, and optional PostgreSQL support
- [ ] Create custom CAUSAL logo, banner, verified screenshots, and demo recording
- [ ] Write `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `LICENSE` (MIT)
- [ ] Add GitHub Actions CI, issue templates, and PR template
- [ ] Obtain owner approval and upload repository to Pala Venkata Ramana's GitHub profile
