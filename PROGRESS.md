# CAUSAL — Engineering Progress Log

**Project:** CAUSAL  
**Creator:** Pala Venkata Ramana  

---

## Phase 0 — Research, Environment Inspection & Planning (2026-12-09)

### Completed Activities
1. **Workspace & Hardware Inspection:**
   - Inspected active directory `c:\Users\HP\OneDrive\Desktop\COMPITATIVE AI` and verified it contains an existing unrelated project (`COMPETITIVE AI COACH`) with no `.git` repository.
   - Isolated CAUSAL planning deliverables cleanly into `CAUSAL/` subdirectory.
   - Inspected host system: Windows 11 (`10.0.26300`), `Intel(R) Core(TM) i7-10610U CPU @ 1.80GHz` (8 logical cores), `15.78 GB` total RAM (`4.96 GB` currently available), `475.68 GB` disk (`326.35 GB` free).
   - Identified active Python runtime (`3.14.6` at `C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe`, `pip 26.1.2`, `sqlite3 3.50.4`) and preinstalled FastAPI/SQLAlchemy/Pytest ecosystem.
   - Identified missing tools: `node`, `npm`, `pnpm`, `git`, `gh`, `docker`, `ollama`, `psql`.
2. **Competitive & Technical Feasibility Research:**
   - Researched Sentry (including cloud-only Seer/Autofix limitations & CVE-2026-90999 indirect prompt-injection risk), GlitchTip, SigNoz, Jaeger, HyperDX, HolmesGPT, Robusta, Keep, SWE-agent, and OpenTelemetry Python 3.14 wheel compatibility.
   - Researched CPU-only 16 GB RAM Ollama coding models (`qwen2.5-coder:1.5b` and `qwen2.5-coder:3b`).
3. **Architecture & Planning Deliverables Generated:**
   - Created `REQUIREMENTS.md`, `ARCHITECTURE.md`, `DEVELOPMENT_ROADMAP.md`, `MASTER_CHECKLIST.md`, `DECISIONS.md`, `APPROVALS.md`, `PROGRESS.md`, `KNOWN_ISSUES.md`.

### Current Status
- **Phase 0:** Approved and pushed to `https://github.com/Venkat-Ramana-1/CAUSAL` (`94c38ac`).
- **Phase 1 (Functional MVP):** Completed and verified (2026-12-10).
  - Created isolated Python 3.14.6 backend `.venv` and built FastAPI + SQLite WAL core (`backend/app/core`), security pipeline (`redactor.py`, `path_jail.py`, `keys.py`), error classifier (`classifier.py`), incident fingerprinter (`fingerprinter.py`), live WebSocket stream (`/ws/live`), and deterministic Rule-Based RCA engine (`rule_based.py`).
  - Built intentionally breakable Signature Demo app (`examples/demo_orders_app`) capturing real `sqlite3.OperationalError` tracebacks and spans.
  - Built React 19 + TypeScript + Vite + Tailwind MVP dashboard (`frontend/`) with Overview, Projects, Live Monitor, Error Explorer, Root Cause Analysis, Settings, dark/light themes, and honest Phase 2–5 roadmap previews.
  - Verified: `8/8 pytest` backend tests passed (`1.09s`), `2/2 vitest` frontend tests passed (`3.45s`), `tsc -b && vite build` passed (`4.78s`), and live `uvicorn` + `run_demo_scenario.py` end-to-end smoke check passed.
- **Phase 2 (AI Intelligence):** Ready to begin upon owner go-ahead.
