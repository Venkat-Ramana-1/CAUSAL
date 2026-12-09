# CAUSAL — Software Requirements & Feasibility Specification

**Project Name:** CAUSAL  
**Tagline:** *Don't just fix the error. Discover why it happened.*  
**Creator:** Pala Venkata Ramana  
**Document Version:** 0.1.0 (Phase 0 Baseline)  
**Status:** Draft for Owner Approval  

---

## 1. Purpose & Mission

CAUSAL is an open-source, local-first AI software failure intelligence platform designed to transform raw runtime errors, logs, traces, and dependency relationships into evidence-backed root cause explanations, interactive architectural visualizations, and human-approved, test-verified code repairs.

**Core Differentiator:** CAUSAL is not a chatbot wrapper over raw log files. It enforces a strict separation between **confirmed empirical facts** (stack frames, recorded span latencies, AST dependency edges, failing assertions) and **AI-generated hypotheses**, requires explicit developer approval before modifying code or pushing to GitHub, and works offline without paid cloud API subscriptions.

---

## 2. Verified Environment & Target Hardware Baseline

### 2.1 Target Baseline (Design Envelope)
- **CPU:** Intel Core i7 U-series, no dedicated GPU required
- **RAM:** 16 GB
- **Storage:** 512 GB SSD
- **OS:** Windows 10 / Windows 11 (plus Linux/Docker support for contributors/CI)

### 2.2 Inspected Development Machine (Phase 0 Reality Check)
Verified directly on this host during Phase 0 inspection:
- **OS:** Windows 11 (`Windows-11-10.0.26300-SP0`)
- **CPU:** `Intel(R) Core(TM) i7-10610U CPU @ 1.80GHz` (4 cores / 8 logical processors)
- **RAM:** `15.78 GB` total physical RAM (`4.96 GB` available at inspection time under current workload)
- **Storage:** `475.68 GB` total (`326.35 GB` free)
- **Installed Runtimes/Tools:**
  - Python `3.14.6` (`C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe`), `pip 26.1.2`, `sqlite3 3.50.4`
  - Preinstalled Python libraries: `fastapi 0.141.1`, `uvicorn 0.52.4`, `pydantic 2.13.5`, `SQLAlchemy 2.0.52`, `aiosqlite 0.22.1`, `httpx 0.28.1`, `pytest 9.1.1`, `pytest-asyncio 1.4.0`
  - VS Code CLI (`code.cmd`), `winget.exe`, `wsl.exe` (WSL command returned access denied inside sandbox)
- **Missing Prerequisites on Host:**
  - `node` / `npm` / `pnpm` (required for React + Vite + TypeScript frontend)
  - `git` / `gh` (required for Git checkpoints, repair branches, and GitHub upload)
  - `ollama` (required for local LLM inference)
  - `docker` / `docker-compose` (required for container testing and Docker deployment)
  - `psql` (optional; SQLite WAL mode covers local development)

---

## 3. Functional Requirements

### FR-01: Project & Workspace Management
- Register local applications or authorized imported repositories as CAUSAL projects.
- Validate workspace paths via canonical path resolution; reject path traversal (`..`), system directories, and unauthorized locations.
- Generate scoped per-project ingestion API keys (`causal_proj_...`) stored as hashes.

### FR-02: Intelligent Error Detection & Telemetry Ingestion
- Collect logs, exceptions, stack traces, HTTP errors, database failures, API timeouts, memory/latency spikes, dependency errors, and configuration errors via REST/OTLP-style JSON endpoints and the Python SDK.
- Normalize incoming events into a canonical telemetry schema with correlation IDs (`trace_id`, `span_id`, `parent_span_id`, `request_id`).
- Automatically classify errors by severity (`critical`, `high`, `medium`, `low`), category (`database`, `network`, `configuration`, `dependency`, `runtime`, `memory`, `performance`), affected component, and timestamp.
- Group related and repeated occurrences into unified **Incidents** using deterministic fingerprinting (normalized exception class + root frame + error pattern) rather than creating duplicate noise.

### FR-03: AI Root Cause Analysis (RCA) Engine
- Correlate stack traces, application logs, execution traces, AST/static dependency graphs, recent Git diffs (when Git is available), and test outcomes.
- Generate structured `RootCauseReport` records containing:
  1. Error summary
  2. Probable root cause
  3. Supporting evidence (linked to concrete event IDs, span IDs, and file line numbers)
  4. Affected files and functions
  5. Relevant source-code locations
  6. Affected services
  7. Possible consequences
  8. Recommended solution
  9. Confidence score (`0.0` to `1.0`, calibrated by evidence strength)
  10. Alternative explanations
- **Mandatory Epistemic Boundary:** Every report MUST clearly distinguish `confirmed_findings` (observed facts from traces/AST/code) from `ai_hypotheses` (inferred explanations).

### FR-04: Trace-Based Time Travel Debugging
- Reconstruct request execution timelines from recorded spans and opt-in safe snapshots: request start, function calls, API calls, DB queries, duration, captured sanitized state snapshots, exceptions, service failures, and completion.
- Provide UI controls: Play, Pause, Previous Event, Next Event, Timeline Scrubber/Seeking, Playback Speed (`0.5x`–`4x`), and Event Type Filters.
- **Honest Scope Guardrail:** Explicitly labeled as **trace-based execution replay** (recorded events & captured snapshots), NOT full deterministic CPU/memory re-execution.

### FR-05: Interactive 2D & 3D Dependency Visualization
- Parse Python source files (AST) and runtime telemetry edges to model: files, functions, API endpoints, databases, and external services as typed nodes with directed dependency edges.
- Visually indicate healthy, degraded, directly failed, and indirectly impacted components.
- Provide interactive zoom, pan/rotate, node search, selection inspector, component-type filtering, failure propagation highlighting, and a **lightweight 2D mode** (React Flow) alongside **3D Dependency Universe** (lazy-loaded Three.js).
- Enforce configurable node/edge caps (e.g., default max 250 visible nodes in 3D, hierarchical clustering above threshold) to protect CPU-only 16 GB RAM laptops.

### FR-06: Failure Propagation Engine
- Traverse upstream/downstream dependency edges from suspected origin failures (e.g., `SQLite/PostgreSQL -> OrderRepository -> CheckoutAPI -> WebClient`).
- Produce an interactive propagation graph showing original suspected failure, directly affected nodes, indirectly affected nodes, timestamps, supporting trace evidence, and estimated blast radius.
- **Causal Integrity Rule:** Never present pure temporal correlation as proven causation unless linked by shared `trace_id`, explicit call edge, or stack frame evidence.

### FR-07: AI Code Repair Assistant (Human-Gated)
- Analyze offending source code locations and generate candidate explanations, unified diff patches, before/after views, performance hints, and recommended regression tests.
- **Hard Safety Rule:** Never alter project source files automatically. Every repair moves through explicit states: `proposed -> previewed -> approved | rejected -> applied | reverted`.
- Support exporting `.patch` files, creating an isolated repair branch (`causal/fix-<incident_id>`), and one-click rollback.

### FR-08: Automated Fix Verification
- After explicit developer approval, execute validation inside an isolated copy/worktree (or container when Docker is enabled):
  1. Syntax & AST parse validation (`py_compile` / `ast.parse`)
  2. Application startup smoke check
  3. Existing unit tests (`pytest`) & integration tests (when configured)
  4. Before-vs-after failure reproduction & regression delta report
- Report explicit, honest verification status: `verified`, `partially_verified`, `failed`, or `untested`.

### FR-09: Failure Simulation Laboratory
- Run controlled fault injections strictly against **authorized local demo/sandbox targets**:
  - Database unavailable / connection refused
  - API downstream timeout
  - Invalid configuration / missing env variable
  - Mock service HTTP 500 failure
  - Artificial response latency injection
  - Missing optional dependency import error
  - Unhandled runtime exception
- Automatically block targets pointing to non-localhost or unauthorized production URLs unless explicitly allowlisted by user configuration.

### FR-10: Optional GitHub Integration
- Connect authorized repositories via user-provided minimum-scope token/OAuth.
- Inspect repository tree, commit history, file diffs, and failed GitHub Actions workflows; correlate recent commits with incident onset timestamps.
- Generate draft Markdown issue reports and suggested PR patches locally; **never push commits, open issues, or create PRs without explicit per-action user confirmation**.

### FR-11: Modular AI Providers & Offline Support
- Implement provider interface supporting:
  1. `rule_based`: Deterministic stack-trace, AST, pattern, and dependency analyzer (always available, zero network/API cost).
  2. `ollama`: Local inference (`http://localhost:11434`), preferring `qwen2.5-coder:3b` or `qwen2.5-coder:1.5b` on CPU-only 16 GB hosts.
  3. `openai_compatible`: Configurable base URL (LM Studio, vLLM, OpenAI, Groq, etc.).
  4. Optional cloud AI providers (disabled unless explicitly configured AND user consents to transmitting sanitized code context).
- Automatic health check & graceful degradation to `rule_based` if an LLM times out, returns invalid JSON, or is unreachable.

### FR-12: Developer Dashboard & Python SDK
- 13 structured dashboard views: Overview, Projects, Live Monitor, Error Explorer, Root Cause Analysis, Execution Timeline, Dependency Universe, AI Repair Studio, Testing Laboratory, GitHub Integration, Reports, Extensions, Settings.
- Dark and light themes, accessible contrast (WCAG AA target), responsive desktop/mobile layout, explicit loading/empty/error states.
- Lightweight `causal-sdk` for Python (`FastAPI` and `Flask` middlewares, decorator/context-manager tracing, exception hooks, correlation ID propagation).

---

## 4. Non-Functional Requirements

| Category | Target Requirement |
| :--- | :--- |
| **Memory Budget** | Backend + Frontend idle < 500 MB RAM; full local stack (excluding Ollama weights) < 1.2 GB RAM; optional Ollama `qwen2.5-coder:1.5b/3b` <= 2.5 GB RAM so system fits within the ~5 GB free RAM envelope. |
| **API Latency** | Telemetry ingest `p95 < 30 ms` locally; rule-based RCA `< 500 ms`; paginated queries `< 100 ms`. |
| **Storage & Retention** | Local-first SQLite WAL mode with configurable retention limits (default 30 days / max event cap), one-click data purge, and optional PostgreSQL backend. |
| **Security & Privacy** | Secret redaction before persistence; strict path traversal blocking; schema validation via Pydantic v2; rate-limited ingestion; audit log of all repair/GitHub/deletion actions; telemetry/logs/AI output treated strictly as **untrusted data** (never `eval`/`exec`/shell-executed). |
| **Testing & Quality** | Automated unit/integration tests for every backend module (`pytest`), frontend unit tests (`vitest`), and E2E flows (`playwright`); zero fabricated metrics or placeholder stubs. |

---

## 5. Feature Feasibility Assessment (Phase 0 Honest Audit)

| Feature | Feasibility | Constraints & Mitigation Strategy |
| :--- | :--- | :--- |
| **Core Backend, SQLite Storage, Error Grouping, Rule-Based RCA** | **High** | Python 3.14.6 + FastAPI + SQLAlchemy + Pytest are already installed and verified. |
| **React + TypeScript Dashboard (13 Views)** | **High (Blocked on Node.js install)** | `node`/`npm` are not yet installed on this host. Once approved & installed, Vite + React + Tailwind runs smoothly. |
| **2D Dependency Graph (React Flow) & 3D Universe (Three.js)** | **High** | Intel UHD integrated graphics on i7-10610U can easily render 100–300 Three.js nodes if instanced/simple geometries are used and 3D canvas is lazy-loaded. Lightweight 2D React Flow mode ensures smooth fallback. |
| **Trace-Based Execution Replay** | **High** | Recording OTel-aligned spans + bounded JSON snapshots is reliable. Deterministic memory state replay is **infeasible** for arbitrary multi-service Python apps without custom VM instrumentation—explicitly excluded and honestly documented. |
| **Local AI via Ollama (`qwen2.5-coder`)** | **Medium (Constrained by RAM & CPU)** | Host currently has `4.96 GB` free RAM and no GPU. `qwen2.5-coder:1.5b` (~1.1 GB) or `3b` (~2.1 GB) is feasible if heavy background apps are closed; 7B+ models will swap/thrash. Rule-based engine ensures full utility without Ollama. |
| **AI Code Repair & Isolated Verification** | **High (Windows-adapted)** | Without Docker installed, Phase 4 verification uses an isolated temporary directory / Git worktree + subprocess `pytest` with timeout & restricted env. Docker sandbox added when Docker Desktop is available. |
| **OpenTelemetry Integration** | **Medium-High** | Core pure-Python OTel packages support Python 3.14, but transitive C-extension exporters like `grpcio` can fail on new Python versions if wheels lag. Mitigation: use HTTP/JSON OTLP or direct FastAPI ingest first, avoiding `grpcio` hard dependency. |
| **GitHub Integration & Repo Upload** | **Medium (Blocked on `git`/`gh` install)** | `git` and `gh` are not installed yet. GitHub API integration works via `httpx` + PAT, while local branch repair/checkout requires `git` installation. |
| **VS Code Extension & Node.js SDK** | **Medium (Later Phase — Phase 5)** | Requires Node.js/TypeScript toolchain; intentionally deferred until core platform is verified. |

---

## 6. Smallest Functional MVP (Phase 1 Definition)

To validate CAUSAL's core value quickly without over-engineering:
1. **Backend Core (`FastAPI` + `SQLite WAL`):** Project creation, scoped ingestion endpoint (`POST /api/v1/telemetry/events`), secret redactor, incident fingerprinting & grouping.
2. **Deterministic Rule-Based RCA Engine:** Extracts stack frames, resolves workspace source files safely, inspects error patterns + local source context, and creates structured `RootCauseReport` entries distinguishing **Confirmed Facts** from **Hypotheses**.
3. **Signature Failing Demo App (`examples/demo_orders_app`):** Minimal real FastAPI + SQLite application with an API endpoint that triggers a genuine database schema/connection failure and emits real telemetry into CAUSAL.
4. **MVP Web UI:** Clean React + Vite dashboard (or if Node.js installation is pending, verified REST + temporary minimal served UI, upgraded immediately once Node.js is installed) exposing **Overview**, **Live Monitor**, **Error Explorer**, **Root Cause Analysis**, and **Projects**.
5. **Automated Test Suite (`pytest`):** Proves real ingestion, secret redaction, incident deduplication, rule-based RCA accuracy, and demo failure detection with zero mocked results.
