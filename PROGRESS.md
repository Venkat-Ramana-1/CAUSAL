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
- **Phase 0:** Approved and pushed to `https://github.com/Venkat-Ramana-1/CAUSAL` (2026-12-10). Installed `Git.MinGit 2.56.1.2`, `GitHub CLI 2.106.1` (authenticated as `Venkat-Ramana-1`), and `Node.js v26.15.0`; initialized Git repository on `main`.
- **Phase 1:** Ready to begin (Functional MVP).
