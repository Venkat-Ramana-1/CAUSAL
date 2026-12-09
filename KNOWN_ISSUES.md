# CAUSAL — Known Issues, Risks & Environment Constraints

**Project:** CAUSAL  
**Last Updated:** 2026-12-09 (Phase 0)  

---

## Active Environment Blockers & Constraints

1. **Frontend & VCS Tooling Resolved (`node`, `npm`, `git`, `gh`)**
   - **Status:** Resolved (2026-12-10). Installed `Node.js v26.15.0`, `Git.MinGit 2.56.1.2`, and `GitHub CLI 2.106.1` via `winget`. Note that full `Git.Git` installer failed requiring UAC elevation, so portable `Git.MinGit` is used instead.

2. **Missing Local AI & Container Tooling (`ollama`, `docker`, `docker-compose`, `psql`)**
   - **Impact:** Local LLM inference (Phase 2) and Docker deployment / container verification (Phase 4/6) cannot run locally until installed.
   - **Workaround / Plan:** Rule-based RCA engine operates without Ollama; native isolated subprocess/worktree verification works without Docker; SQLite WAL works without PostgreSQL.

3. **WindowsApps Python Execution Alias Shadowing**
   - **Symptom:** Running bare `python` fails in restricted environments because `C:\Users\HP\AppData\Local\Microsoft\WindowsApps\python.exe` appears before `C:\Users\HP\AppData\Local\Python\bin` on `PATH`.
   - **Mitigation:** Explicitly invoke `C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe` to create `CAUSAL/backend/.venv`, then run via `.venv\Scripts\python.exe`.

4. **Available RAM Constraint (`4.96 GB` Free of `15.78 GB`)**
   - **Impact:** Running VS Code + Browser + Vite + FastAPI + Docker + large Ollama models simultaneously could trigger Windows memory paging/thrashing.
   - **Mitigation:** Lazy-load 3D Three.js & Monaco Editor; default to 2D React Flow mode; use `qwen2.5-coder:1.5b` (~1.1 GB) or `qwen2.5-coder:3b` (~2.1 GB) instead of 7B+ models; enforce graph node limits and pagination.

5. **Workspace Inside OneDrive & Pre-Existing Unrelated Project**
   - **Symptom:** `c:\Users\HP\OneDrive\Desktop\COMPITATIVE AI` contains `COMPETITIVE AI COACH` files and is synced by OneDrive, which frequently causes file locks on `.git`, `node_modules`, `.venv`, and SQLite `-wal`/`-shm` files.
   - **Mitigation:** Isolated CAUSAL into `CAUSAL/` subfolder during Phase 0; raised relocation outside OneDrive in `APPROVALS.md`.

6. **WSL Sandbox Access Denied (`Wsl/E_ACCESSDENIED`)**
   - **Symptom:** `wsl --status` returned `Wsl/E_ACCESSDENIED` inside the current command sandbox, so WSL2 readiness for Docker Desktop could not be verified.

7. **Python 3.14 Transitive Wheel Risk**
   - **Risk:** Some third-party Python C-extension packages (e.g., `grpcio`) may lag behind Python 3.14 prebuilt Windows wheels.
   - **Mitigation:** Avoid gRPC exporters in favor of pure-Python HTTP/JSON OTLP endpoints; verify `pip install` cleanly inside `.venv` during Phase 1 setup.

8. **Trace Replay Scope Boundary**
   - **Constraint:** Arbitrary full-process deterministic memory/state time-travel debugging is impractical across async I/O without custom interpreter hooks. CAUSAL implements **trace-based execution replay** (spans + sanitized state snapshots) and documents this honestly.

9. **Node.js v26 `localStorage` Test Warning & `npm audit` Dev Dependencies**
   - **Symptom:** Running Vitest on Node `v26.15.0` logs `ExperimentalWarning: localStorage is not available because --localstorage-file was not provided`. Also `npm install` reported `esbuild` script notice and `1 moderate, 2 critical` advisories in dev dependencies.
   - **Mitigation:** `App.tsx` defensively guards `window.localStorage` access so UI/tests never crash; dependency audit & upgrades tracked for Phase 6 hardening.

10. **Local Proxy Bypass for Loopback Telemetry**
    - **Symptom:** Corporate or sandboxed `HTTP_PROXY` environment variables intercept `127.0.0.1` traffic (`400 Direct IP access is not allowed`).
    - **Mitigation:** `CausalTelemetryClient` disables `trust_env` when targeting `127.0.0.1` or `localhost`.
