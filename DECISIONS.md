# CAUSAL — Architecture Decision Records (ADRs)

**Project Name:** CAUSAL  
**Creator:** Pala Venkata Ramana  

---

### ADR-001: Isolate CAUSAL Inside `CAUSAL/` Subdirectory
- **Context:** The active workspace (`c:\Users\HP\OneDrive\Desktop\COMPITATIVE AI`) already contains an existing FastAPI application (`COMPETITIVE AI COACH`: `app/`, `competitive_ai.db`, `.env`, `requirements.txt`).
- **Decision:** Place all CAUSAL files inside `c:\Users\HP\OneDrive\Desktop\COMPITATIVE AI\CAUSAL\` during Phase 0 rather than modifying or deleting existing files.
- **Consequences:** Existing project files remain untouched; CAUSAL gets a clean repo boundary ready for `git init`. Pending owner approval in `APPROVALS.md` on whether to keep it here or move outside OneDrive.

### ADR-002: Local-First Storage with SQLite WAL (Optional PostgreSQL)
- **Context:** Target developers run CAUSAL on standard Windows laptops (16 GB RAM, no Docker required for basic dev).
- **Decision:** Use SQLAlchemy 2.0 async ORM defaulting to SQLite (`3.50.4`) in WAL (`Write-Ahead Logging`) mode, with clean schema compatibility for optional PostgreSQL deployment.
- **Consequences:** Zero external database installation needed for MVP; supports concurrent telemetry ingestion and dashboard reads; data stays local by default.

### ADR-003: Dual 2D (React Flow) + Lazy-Loaded 3D (Three.js) Graph Architecture
- **Context:** The host runs an Intel Core i7-10610U with integrated graphics and ~5 GB free RAM. Heavy continuous WebGL scenes degrade laptop battery and responsiveness.
- **Decision:** Provide React Flow as the crisp, lightweight 2D default mode and lazy-load Three.js only when switching to Dependency Universe 3D, with configurable node limits (250 nodes default) and clustering.
- **Consequences:** Useful architectural debugging on low-power machines without sacrificing 3D visual clarity.

### ADR-004: Honest Trace-Based Execution Replay
- **Context:** Full deterministic replay of multi-service Python applications requires heavy VM/record-replay instrumentation and easily fails across external I/O.
- **Decision:** Implement trace-based execution replay using recorded spans, durations, call hierarchy, exception payloads, and opt-in sanitized snapshots. Explicitly document this boundary rather than claiming deterministic state reconstruction.
- **Consequences:** High reliability, low runtime overhead, and complete technical honesty.

### ADR-005: Modular AI Providers with Rule-Based Baseline & Lightweight Ollama
- **Context:** Users may lack paid API keys or GPUs, and host RAM headroom is ~5 GB.
- **Decision:** Build `rule_based` deterministic analysis as a first-class baseline (stack frames, AST context, DB/network heuristics), pair with Ollama (`qwen2.5-coder:3b` or `qwen2.5-coder:1.5b` recommended), and validate all LLM outputs through Pydantic schemas with automatic fallback.
- **Consequences:** CAUSAL works out-of-the-box offline with zero API keys; cloud LLMs remain strictly opt-in.

### ADR-006: Treat All Telemetry, Repositories, and AI Outputs as Untrusted
- **Context:** Autonomous debugging agents can be compromised by malicious log payloads (indirect prompt injection, e.g., *PhantomFix*) or poisoned repositories.
- **Decision:** Enforce secret redaction prior to storage/LLM calls, wrap telemetry/source strings in untrusted data delimiters, disallow shell execution of any extracted/AI string, enforce path jails, and gate every file write and GitHub action behind explicit human approval logged in `audit_logs`.
- **Consequences:** Prevents silent code corruption, data leaks, and command injection.

### ADR-007: Isolated Verification Without Hard Docker Dependency
- **Context:** Docker Desktop is not currently installed on this Windows host.
- **Decision:** Phase 4 verification copies or `git worktree`-clones the target repository into an isolated temporary sandbox directory, executes syntax/startup checks and `pytest` in a clean subprocess with restricted env and timeouts, and optionally uses Docker containers when Docker is available.
- **Consequences:** Verification works natively on Windows 11 today and upgrades cleanly to containers in CI/Docker setups.

### ADR-008: Python 3.14 Virtual Environment & HTTP/JSON OTLP Transport
- **Context:** Host has Python 3.14.6 installed; WindowsApps `python.exe` alias shadows the real binary on PATH, and C-extension gRPC packages (`grpcio`) often lag behind newest Python minor versions.
- **Decision:** Always invoke `C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe` to create an isolated `backend/.venv`, and standardize telemetry ingestion on OpenTelemetry-compatible HTTP/JSON rather than gRPC.
- **Consequences:** Eliminates PATH alias failures and C-compiler wheel bottlenecks.

### ADR-009: Open-Source License & Roadmap Naming Alignment
- **Context:** Section 13 specifies MIT license unless owner chooses otherwise; Section 7 lists `ROADMAP.md` while Section 17 requires `DEVELOPMENT_ROADMAP.md`.
- **Decision:** Use `DEVELOPMENT_ROADMAP.md` as specified for Phase 0 and adopt MIT as default license pending owner confirmation in `APPROVALS.md` (an alias pointer or `ROADMAP.md` summary can be added in Phase 6 if desired).
