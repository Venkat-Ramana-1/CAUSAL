# CAUSAL — Decisions & Actions Requiring Owner Approval

**Project Owner:** Pala Venkata Ramana  
**Status:** Phase 0 Approved by Owner (2026-12-10)  

The owner reviewed Phase 0 deliverables and approved the following decisions:

---

## 1. Repository & Workspace Location
- **Approved Option:** Keep `CAUSAL/` at `c:\Users\HP\OneDrive\Desktop\COMPITATIVE AI\CAUSAL\` (preserving existing `COMPETITIVE AI COACH` files untouched) and initialize a dedicated public GitHub repository `CAUSAL`.

## 2. Installation of Missing Host Prerequisites
- **Approved & Installed (2026-12-10):**
  - **Git for Windows (`Git.MinGit` `2.56.1.2`)** — Installed via `winget` (`Git.Git` installer failed requiring UAC admin prompt, resolved cleanly with `Git.MinGit`).
  - **GitHub CLI (`gh` `2.106.1`)** — Installed via `winget` and authenticated to `Venkat-Ramana-1`.
  - **Node.js LTS (`v26.15.0`)** — Installed via `winget`.
  - *(`Ollama` and `Docker Desktop` remain optional for later phases.)*

## 3. Smallest Functional MVP (Phase 1 Scope)
- **Approved:** Proceed with Phase 1 MVP (`FastAPI`, `SQLite WAL`, secret redaction, path jail, project registry, telemetry ingestion, incident fingerprinting, deterministic rule-based RCA, failing `demo_orders_app`, initial React dashboard pages, and `pytest` suite).

## 4. Python Version Strategy
- **Approved:** Proceed with installed Python `3.14.6` (`C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe`) inside an isolated `CAUSAL/backend/.venv`.

## 5. Open-Source License & Attribution
- **Approved:** **MIT License**, copyright **Pala Venkata Ramana** ([LICENSE](LICENSE)).

## 6. GitHub Profile Upload & Access Governance
- **Approved:** Public GitHub repository `https://github.com/Venkat-Ramana-1/CAUSAL` under owner's GitHub profile (`Venkat-Ramana-1`), pushing Phase 0 checkpoint first and milestone commits as phases complete.

## 7. Cloud AI & Telemetry Privacy Default
- **Approved:** Local-first privacy default (`rule_based` + local `ollama` only; zero external cloud LLM calls without explicit opt-in).
