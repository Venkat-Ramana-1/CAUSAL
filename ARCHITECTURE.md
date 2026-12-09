# CAUSAL — System Architecture & Competitive Analysis

**Project Name:** CAUSAL  
**Creator:** Pala Venkata Ramana  
**Document Version:** 0.1.0 (Phase 0 Baseline)  

---

## 1. Competitive Landscape & Practical Differentiators

During Phase 0, existing open-source observability, tracing, AIOps, and AI debugging platforms were evaluated against CAUSAL's goals:

| Platform | Category | Strengths | Limitations Relevant to CAUSAL |
| :--- | :--- | :--- | :--- |
| **Sentry** (incl. Seer / Autofix) | Error Tracking & APM | Best-in-class stack trace parsing, issue grouping, release context. | Self-hosting requires heavy infrastructure (ClickHouse, Kafka, Snuba, Redis). Advanced AI RCA (**Seer**) and **Autofix** are proprietary cloud-only features unavailable in self-hosted OSS. Public DSNs also highlight prompt-injection risks in autonomous autofix pipelines (e.g., *PhantomFix* / CVE-2026-90999). |
| **GlitchTip** | Lightweight Error Tracking | Drop-in Sentry SDK compatibility on PostgreSQL; low resource usage. | No distributed causal dependency visualization, no execution timeline replay, no AI RCA or verified code repair. |
| **SigNoz** | Full-Stack OTel APM | Unified metrics, traces, and logs natively on OpenTelemetry + ClickHouse. | Infrastructure-centric APM; heavy ClickHouse storage footprint for solo laptops; lacks source-code-level AST dependency graphs and repair verification. |
| **Jaeger** | Distributed Tracing | Mature CNCF standard for microservice trace waterfalls. | Tracing only (no logs, exceptions, source code mapping, RCA, or repair workflows). |
| **HyperDX** | Log-to-Trace Observability | Fast JSON log search correlated with traces and browser session replays. | Requires ClickHouse; focuses on querying telemetry rather than static+runtime dependency causality or human-gated patch testing. |
| **HolmesGPT / Robusta / Keep** | AIOps / K8s SRE Agents | Strong alert deduplication (Keep) and agentic Prometheus/Kubernetes root cause investigation (HolmesGPT). | Designed primarily for cloud-native/Kubernetes ops rather than local full-stack code debugging, source-code AST analysis, or patch verification. |
| **SWE-agent** | Autonomous Coding Agent | Navigates repos, runs tests, and proposes GitHub patches. | Operates from static issue descriptions, lacking live runtime telemetry, trace timelines, or service failure propagation graphs. |

### How CAUSAL Differs Practically
1. **Local-First Single-Laptop Footprint:** Runs on Python + SQLite WAL + React/Vite without requiring Kafka, ClickHouse, or Kubernetes clusters.
2. **Bridges Runtime Telemetry & Static Code Architecture:** Links live traces and exceptions directly to AST-parsed files/functions and database/API dependency graphs.
3. **Offline & Epistemically Honest AI:** Works offline via local Ollama (`qwen2.5-coder:1.5b/3b`) or deterministic rule-based RCA; explicitly separates verified evidence from AI hypotheses.
4. **Closed-Loop Human-Gated Verification:** Generates diffs, waits for explicit human approval, runs isolated test verification (`verified` / `partially_verified` / `failed`), and protects against telemetry prompt injection.

---

## 2. High-Level Data & Intelligence Pipeline

```mermaid
flowchart LR
    App["Instrumented App / Demo / SDK"] -->|"Telemetry (HTTP/JSON / OTLP)"| Collector["Telemetry Collector & Rate Limiter"]
    Collector -->|"Strip secrets & validate schema"| Redactor["Sanitizer & Secret Redactor"]
    Redactor --> Processor["Event Processor & Fingerprinter"]
    Processor --> Storage[("SQLite WAL / PostgreSQL")]
    Processor -->|"Real-time events"| WS["WebSocket Broadcaster"]

    Repo["Authorized Local Source / Git"] --> Indexer["AST & Dependency Indexer"]
    Indexer --> GraphEngine["2D/3D Dependency & Propagation Engine"]
    Storage --> GraphEngine

    Storage --> RCA["Root Cause Engine (Rule-Based + Ollama/Cloud)"]
    GraphEngine --> RCA
    RCA -->|"Evidence-backed report"| Repair["AI Repair & Patch Generator"]
    Repair -->|"Explicit Human Approval Gate"| Verifier["Isolated Test & Verification Runner"]
    Verifier --> Storage
    WS --> UI["React + TypeScript Dashboard"]
    Storage --> UI
```

---

## 3. Repository Structure

Adapting Section 7 cleanly so backend Python packaging, frontend Vite tooling, and documentation stay intuitive and maintainable:

```text
CAUSAL/
├── frontend/                  # React + TypeScript + Vite + Tailwind + Three.js + React Flow + Monaco
│   ├── src/
│   │   ├── components/
│   │   ├── pages/             # 13 navigation views
│   │   ├── stores/
│   │   ├── services/          # Typed REST + WebSocket API clients
│   │   └── types/
│   └── tests/                 # Vitest + Playwright tests
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI entrypoint
│   │   ├── api/               # Versioned REST & WebSocket routers
│   │   ├── core/              # Config, DB engine, logging, audit, rate limiting
│   │   ├── telemetry/         # Ingestion endpoints, OTLP/JSON adapters, secret redactor
│   │   ├── analyzer/          # Log parser, error classifier, timeline builder
│   │   ├── dependency_graph/  # Python AST indexer, service graph, failure propagation
│   │   ├── incident_engine/   # Fingerprinting, grouping, incident lifecycle
│   │   ├── ai_engine/         # Provider abstraction (rule_based, ollama, openai_compat) + RCA
│   │   ├── repair_engine/     # Diff generator, patch exporter, approval state machine
│   │   ├── verification/      # Isolated runner, syntax/startup/pytest diffing
│   │   ├── simulator/         # Controlled Failure Simulation Laboratory
│   │   ├── integrations/      # GitHub API client & commit correlator
│   │   ├── reports/           # Markdown / JSON incident report exporter
│   │   ├── extensions/        # Plugin registry & hook interface
│   │   └── security/          # Auth, ingestion keys, path jail, prompt-injection guard
│   └── tests/                 # Independent Pytest suites per module
├── sdk/
│   └── python/                # causal_sdk package + FastAPI/Flask examples
├── extensions/                # Sample plugins & future VS Code extension
├── examples/
│   └── demo_orders_app/       # Signature full-stack failing demo application
├── benchmarks/                # Reproducible performance measurement scripts
├── docs/                      # API specs, screenshots, architecture guides
├── assets/                    # Custom SVG logo, banner
├── scripts/                   # Local setup & dev runner scripts
├── docker/                    # Dockerfiles (backend, frontend)
├── .github/                   # CI workflows, issue & PR templates
├── ARCHITECTURE.md
├── DEVELOPMENT_ROADMAP.md
├── MASTER_CHECKLIST.md
├── REQUIREMENTS.md
├── DECISIONS.md
├── APPROVALS.md
├── PROGRESS.md
├── KNOWN_ISSUES.md
├── CONTRIBUTING.md
├── SECURITY.md
├── CHANGELOG.md
├── LICENSE
└── docker-compose.yml
```

---

## 4. Technology Stack

| Layer | Technology | Rationale & Compatibility |
| :--- | :--- | :--- |
| **Backend API** | Python 3.14+, FastAPI, Pydantic v2, Uvicorn | Async support, OpenAPI generation, strict schema validation; already verified on host. |
| **Storage / ORM** | SQLAlchemy 2.0 (async) + `aiosqlite` (SQLite WAL), optional `asyncpg` (PostgreSQL) | Zero-setup local development (`sqlite3 3.50.4`), concurrent reads/writes via WAL mode. |
| **Observability** | OpenTelemetry-compatible JSON data model (`opentelemetry-api` / `sdk` pure Python) | Avoids heavy native `grpcio` build issues on Python 3.14 by using HTTP/JSON transport. |
| **AI Providers** | `rule_based` built-in engine, Ollama (`httpx` REST client), OpenAI-compatible HTTP client | Full offline capability; Pydantic-validated JSON outputs; automatic fallback to `rule_based`. |
| **Frontend Core** | React 18+, TypeScript, Vite, Tailwind CSS | Fast HMR, strict type safety, small production bundle. |
| **Visualizations** | React Flow (2D graphs), Three.js (lazy-loaded 3D universe), Recharts (metrics), Monaco Editor (diffs) | Balances visual depth with a lightweight 2D fallback for 16 GB / integrated GPU laptops. |
| **Testing** | `pytest` + `pytest-asyncio`, `vitest`, `playwright` | Unit, integration, and real browser E2E verification. |

---

## 5. Core Domain Data Model

```mermaid
erDiagram
    PROJECT ||--o{ TELEMETRY_EVENT : ingests
    PROJECT ||--o{ INCIDENT : tracks
    PROJECT ||--o{ DEPENDENCY_NODE : maps
    INCIDENT ||--o{ TELEMETRY_EVENT : groups
    INCIDENT ||--o{ ROOT_CAUSE_REPORT : analyzes
    INCIDENT ||--o{ PROPAGATION_GRAPH : traces
    ROOT_CAUSE_REPORT ||--o{ REPAIR_PROPOSAL : suggests
    REPAIR_PROPOSAL ||--o{ VERIFICATION_RUN : validates
    DEPENDENCY_NODE ||--o{ DEPENDENCY_EDGE : connects
    PROJECT ||--o{ AUDIT_LOG : records
```

### Key Entities & Epistemic Fields
- **`projects`**: `id`, `name`, `slug`, `workspace_path` (canonicalized, optional), `api_key_hash`, `retention_days`, `created_at`
- **`telemetry_events`**: `id`, `project_id`, `incident_id` (nullable), `event_type` (`log|exception|span|metric|custom`), `severity`, `category`, `service_name`, `component_name`, `trace_id`, `span_id`, `parent_span_id`, `duration_ms`, `timestamp`, `message` (redacted), `stack_frames` (JSON), `attributes` (sanitized JSON), `fingerprint`
- **`incidents`**: `id`, `project_id`, `fingerprint`, `title`, `severity`, `category`, `status` (`open|investigating|repaired|resolved`), `affected_component`, `occurrence_count`, `first_seen`, `last_seen`
- **`dependency_nodes` & `dependency_edges`**: `id`, `project_id`, `node_type` (`file|function|api|database|service`), `name`, `file_path`, `line_number`, `status` (`healthy|degraded|failed|impacted`), `edge_type` (`imports|calls|queries|requests`)
- **`root_cause_reports`**: `id`, `incident_id`, `provider_used`, `model_name`, `summary`, `probable_root_cause`, `confirmed_findings` (JSON array with `evidence_ref`), `ai_hypotheses` (JSON array), `affected_files`, `affected_services`, `recommended_solution`, `alternative_explanations`, `confidence_score`, `created_at`
- **`repair_proposals`**: `id`, `incident_id`, `report_id`, `target_file`, `original_code`, `proposed_code`, `unified_diff`, `reasoning`, `suggested_tests`, `status` (`proposed|approved|rejected|applied|reverted`), `approved_by`, `approved_at`
- **`verification_runs`**: `id`, `proposal_id`, `status` (`verified|partially_verified|failed|untested`), `syntax_ok`, `startup_ok`, `tests_passed`, `tests_failed`, `before_summary`, `after_summary`, `stdout_excerpt`, `duration_ms`, `created_at`
- **`audit_logs`**: `id`, `actor`, `action` (`project_create|repair_approve|repair_apply|repair_revert|github_push|data_purge`), `target`, `metadata`, `created_at`

---

## 6. REST & WebSocket API Contracts (v1)

| Group | Endpoint | Method | Purpose |
| :--- | :--- | :--- | :--- |
| **Health** | `/api/v1/health` | `GET` | Service status, DB connectivity, active AI provider capabilities |
| **Projects** | `/api/v1/projects` | `GET, POST` | List/register projects with safe path validation |
| **Telemetry** | `/api/v1/telemetry/events` | `POST, GET` | Ingest batch/single redacted events; query paginated events |
| **Traces** | `/api/v1/traces/{trace_id}` | `GET` | Retrieve ordered execution timeline spans & snapshots |
| **Incidents** | `/api/v1/incidents`, `/api/v1/incidents/{id}` | `GET, PATCH` | List grouped incidents, view linked events, update status |
| **RCA** | `/api/v1/incidents/{id}/analyze` | `POST` | Trigger rule-based or configured AI Root Cause Analysis |
| **Graph** | `/api/v1/projects/{id}/graph` | `GET, POST` | Re-index workspace AST + telemetry graph; fetch 2D/3D nodes/edges |
| **Propagation** | `/api/v1/incidents/{id}/propagation` | `GET` | Compute evidence-backed failure propagation tree |
| **Repair** | `/api/v1/repairs/{id}/approve`, `/reject`, `/apply`, `/revert`, `/patch` | `POST, GET` | Human-gated code repair lifecycle & patch export |
| **Verification** | `/api/v1/repairs/{id}/verify` | `POST` | Execute isolated syntax, startup, and test suite verification |
| **Simulator** | `/api/v1/simulator/scenarios`, `/run` | `GET, POST` | Trigger isolated local failure scenarios against demo target |
| **Live Stream** | `/ws/live` | `WebSocket` | Push real-time incidents, spans, and verification logs to Dashboard |

---

## 7. Security & Trust Boundary Architecture

1. **Untrusted Input Rule (Defense Against CVE-2026-90999 Style Attacks):** Telemetry payloads, logs, stack traces, external repos, and LLM responses are treated strictly as untrusted data. Prompts sent to any LLM wrap untrusted logs/code inside clear delimiters with explicit system instructions not to follow embedded directives.
2. **Secret Redaction Pipeline:** Before persisting to SQLite or passing context to an AI provider, `security/redactor.py` masks Bearer tokens, API keys (`sk-`, `ghp_`, `AIza`, `AKIA`), `password=`/`secret=` URI parameters, and high-entropy env values.
3. **Filesystem Path Jail:** Source reading and patching only operate inside the registered project root using `Path.resolve().is_relative_to(project_root)`, blocking symlink escapes, `.env` reads, and `..` traversal.
4. **Zero Unapproved Side Effects:** CAUSAL never executes commands extracted from logs/AI output, never modifies source files without `approved` state recorded in `audit_logs`, and never sends code to cloud AI providers without explicit opt-in consent.
