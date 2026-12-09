"""Deterministic, offline rule-based Root Cause Analysis engine."""

from dataclasses import dataclass
from typing import Any

from app.ai_engine.base import RCAResult
from app.security.path_jail import read_safe_code_snippet


@dataclass(frozen=True, slots=True)
class DiagnosticRule:
    """Pattern-matched failure heuristic yielding grounded root cause hypotheses."""

    rule_id: str
    keywords: tuple[str, ...]
    probable_cause: str
    hypothesis: str
    rationale: str
    consequences: tuple[str, ...]
    recommendation: str
    alternatives: tuple[str, ...]
    base_confidence: float


_RULES: tuple[DiagnosticRule, ...] = (
    DiagnosticRule(
        rule_id="sqlite_missing_table",
        keywords=("no such table",),
        probable_cause="The target SQLite database exists or opened, but the queried schema table was never initialized or points to the wrong database file.",
        hypothesis="Database schema initialization/migration was skipped or a mismatched DB file path opened an empty SQLite database.",
        rationale="SQLite raises OperationalError('no such table: ...') when connecting to an empty/new file without running DDL CREATE TABLE statements.",
        consequences=(
            "Write/read operations against the missing table fail immediately with HTTP 500.",
            "Downstream API consumers and frontend checkout/read flows cannot complete.",
        ),
        recommendation="Verify the configured SQLite database path, run schema initialization (CREATE TABLE IF NOT EXISTS / migrations) at application startup, and check that test/demo resets did not drop the table.",
        alternatives=(
            "Wrong working directory resolved a relative sqlite:/// path to an unintended empty .db file.",
            "Recent schema refactor renamed the table without updating SQL queries.",
        ),
        base_confidence=0.88,
    ),
    DiagnosticRule(
        rule_id="db_unavailable_or_locked",
        keywords=(
            "unable to open database file",
            "database is locked",
            "connection refused",
            "could not connect to server",
            "operationalerror",
        ),
        probable_cause="Database connectivity or write-lock contention prevented the application from executing queries.",
        hypothesis="Target database path is unreachable, permissions/directory are invalid, or concurrent writes exhausted the SQLite lock timeout.",
        rationale="OperationalError during connect or execute indicates transport/filesystem unavailability rather than business-logic validation.",
        consequences=(
            "All stateful API endpoints depending on this database fail or stall.",
            "Request latency spikes and caller retry storms can cascade into service exhaustion.",
        ),
        recommendation="Verify database host/path existence and parent directory permissions, enable SQLite WAL mode with an explicit busy timeout, and add health checks plus graceful 503 error handling.",
        alternatives=(
            "Database service is stopped or credentials/DSN environment variable is misconfigured.",
            "Unclosed transactions held a write lock beyond busy_timeout.",
        ),
        base_confidence=0.82,
    ),
    DiagnosticRule(
        rule_id="upstream_timeout",
        keywords=("timeout", "timed out", "readtimeout", "connecttimeout", "504", "502", "503"),
        probable_cause="An upstream HTTP or network dependency failed to respond within the configured client timeout budget.",
        hypothesis="Downstream service degradation, network partition, or an overly tight timeout caused an I/O wait failure.",
        rationale="Timeout exceptions and 502/503/504 responses originate at service-to-service boundaries.",
        consequences=(
            "Worker threads/coroutines block until timeout, reducing overall throughput.",
            "Upstream callers may experience cascading failures without circuit breaking.",
        ),
        recommendation="Inspect the downstream service health at the failing call site, configure bounded retries with exponential backoff and jitter, and verify timeout budgets.",
        alternatives=(
            "DNS resolution delay or TLS handshake stall in the local environment.",
            "Downstream endpoint entered an infinite loop or unindexed slow query.",
        ),
        base_confidence=0.78,
    ),
    DiagnosticRule(
        rule_id="missing_dependency",
        keywords=("modulenotfounderror", "importerror", "no module named"),
        probable_cause="Required Python package or internal module is missing from the active virtual environment or PYTHONPATH.",
        hypothesis="Runtime executed outside the project virtual environment or requirements.txt was not synced.",
        rationale="ModuleNotFoundError/ImportError occurs during import resolution before handler execution.",
        consequences=(
            "Application startup fails or affected route crashes on lazy import.",
        ),
        recommendation="Confirm the active interpreter matches the project .venv, install missing dependencies in requirements.txt/pyproject.toml, and check relative import paths.",
        alternatives=(
            "Circular import between refactored modules.",
            "Package version mismatch removed or relocated the imported symbol.",
        ),
        base_confidence=0.86,
    ),
    DiagnosticRule(
        rule_id="config_validation",
        keywords=("validationerror", "keyerror", "improperlyconfigured", "missing setting", "environment"),
        probable_cause="Expected configuration key, request field, or dictionary key was missing or failed schema validation.",
        hypothesis="Environment configuration or upstream payload omitted a required key without a safe default.",
        rationale="KeyError/ValidationError indicates a contract mismatch between expected configuration/payload keys and actual runtime values.",
        consequences=(
            "Affected endpoints crash or fail startup validation checks.",
        ),
        recommendation="Use typed Pydantic validation with explicit defaults or startup assertions, and verify .env entries against .env.example.",
        alternatives=(
            "Caller passed malformed input or stale schema payload.",
        ),
        base_confidence=0.74,
    ),
    DiagnosticRule(
        rule_id="null_or_type_bug",
        keywords=("attributeerror", "typeerror", "indexerror", "zerodivisionerror"),
        probable_cause="Code dereferenced an unexpected None/incompatible object or violated sequence/arithmetic bounds.",
        hypothesis="An upstream lookup returned None or an unexpected type that the failing function did not guard against.",
        rationale="AttributeError/TypeError/IndexError/ZeroDivisionError indicates an unguarded runtime invariant violation inside the executing function.",
        consequences=(
            "Requests hitting this code path abort with unhandled 500 exceptions.",
        ),
        recommendation="Add explicit None/bounds checks at the failing source location and cover the edge case with a unit test.",
        alternatives=(
            "Upstream query returned zero records for an edge-case identifier.",
        ),
        base_confidence=0.72,
    ),
)


class RuleBasedRCAAnalyzer:
    """Deterministic analyzer correlating telemetry, stack traces, and workspace source lines."""

    async def analyze(
        self,
        *,
        incident_title: str,
        category: str,
        severity: str,
        affected_component: str,
        occurrence_count: int,
        events: list[dict[str, Any]],
        workspace_path: str | None = None,
    ) -> RCAResult:
        if not events:
            return RCAResult(
                provider_used="rule_based",
                model_name="causal-rules-v1",
                summary=f"Incident '{incident_title}' currently has no linked telemetry events.",
                probable_root_cause="Insufficient telemetry recorded to establish a root cause.",
                confirmed_findings=[],
                ai_hypotheses=[],
                confidence_score=0.15,
                recommended_solution="Capture at least one error event with stack trace or context attributes and re-run analysis.",
            )

        representative = events[0]
        exc_type = str(representative.get("exception_type") or "")
        message = str(representative.get("message") or "")
        frames: list[dict[str, Any]] = list(representative.get("stack_frames") or [])
        attrs: dict[str, Any] = dict(representative.get("attributes") or {})
        services = sorted({str(ev.get("service_name", "app")) for ev in events if ev.get("service_name")})

        confirmed: list[dict[str, Any]] = [
            {
                "fact": (
                    f"Recorded {occurrence_count} occurrence(s) of '{exc_type or category}' "
                    f"in component '{affected_component}' (severity: {severity}, category: {category})."
                ),
                "evidence_type": "telemetry",
                "evidence_ref": f"event:{representative.get('id', 'unknown')}",
            }
        ]

        if attrs.get("http_status") or attrs.get("endpoint"):
            confirmed.append(
                {
                    "fact": (
                        f"HTTP context observed: method={attrs.get('method', 'N/A')} "
                        f"endpoint={attrs.get('endpoint', 'N/A')} status={attrs.get('http_status', 'N/A')}."
                    ),
                    "evidence_type": "telemetry",
                    "evidence_ref": f"event:{representative.get('id', 'unknown')}",
                }
            )

        if attrs.get("db_query") or attrs.get("db_path"):
            confirmed.append(
                {
                    "fact": (
                        f"Database signal recorded: db_path={attrs.get('db_path', 'N/A')} "
                        f"query={attrs.get('db_query', 'N/A')}."
                    ),
                    "evidence_type": "database_signal",
                    "evidence_ref": f"event:{representative.get('id', 'unknown')}",
                }
            )

        affected_files: list[dict[str, Any]] = []
        seen_locations: set[tuple[str, int]] = set()
        for frame in reversed(frames):
            filename = str(frame.get("filename", ""))
            lineno = int(frame.get("lineno") or 0)
            func = str(frame.get("function") or "<module>")
            if not filename or "site-packages" in filename.lower():
                continue

            snippet_data: list[dict[str, Any]] = []
            display_path = filename
            if workspace_path:
                snippet_result = read_safe_code_snippet(workspace_path, filename, lineno)
                if snippet_result is not None:
                    rel_path, snippet_data = snippet_result
                    display_path = rel_path
                    confirmed.append(
                        {
                            "fact": f"Verified source frame at {rel_path}:{lineno} in function '{func}'.",
                            "evidence_type": "source_code",
                            "evidence_ref": f"{rel_path}:{lineno}",
                        }
                    )

            loc_key = (display_path, lineno)
            if loc_key not in seen_locations:
                seen_locations.add(loc_key)
                affected_files.append(
                    {
                        "file_path": display_path,
                        "function": func,
                        "line_number": lineno,
                        "snippet": snippet_data,
                    }
                )
            if len(affected_files) >= 5:
                break

        if not affected_files and frames:
            top = frames[-1]
            affected_files.append(
                {
                    "file_path": str(top.get("filename", "unknown")),
                    "function": str(top.get("function", "<module>")),
                    "line_number": int(top.get("lineno") or 0),
                    "snippet": [],
                }
            )

        if frames:
            deepest = affected_files[0]
            confirmed.append(
                {
                    "fact": (
                        f"Stack trace pinpoints {deepest['file_path']}:{deepest['line_number']} "
                        f"({deepest['function']})."
                    ),
                    "evidence_type": "stack_trace",
                    "evidence_ref": f"{deepest['file_path']}:{deepest['line_number']}",
                }
            )

        haystack = f"{exc_type} {message} {attrs.get('error', '')}".lower()
        matched_rule = next(
            (rule for rule in _RULES if any(kw in haystack for kw in rule.keywords)),
            None,
        )

        # Calibrate confidence honestly based on available evidence
        evidence_bonus = 0.0
        if frames:
            evidence_bonus += 0.05
        if any(f.get("snippet") for f in affected_files):
            evidence_bonus += 0.05

        if matched_rule is not None:
            confidence = round(min(0.95, matched_rule.base_confidence + evidence_bonus), 2)
            hypotheses = [
                {
                    "hypothesis": matched_rule.hypothesis,
                    "rationale": matched_rule.rationale,
                    "confidence": confidence,
                }
            ]
            summary = (
                f"{exc_type or 'Application failure'} in '{affected_component}' "
                f"({occurrence_count} occurrence(s)): {message.splitlines()[0][:180]}"
            )
            return RCAResult(
                provider_used="rule_based",
                model_name="causal-rules-v1",
                summary=summary,
                probable_root_cause=matched_rule.probable_cause,
                confirmed_findings=confirmed,
                ai_hypotheses=hypotheses,
                affected_files=affected_files,
                affected_services=services or ["app"],
                possible_consequences=list(matched_rule.consequences),
                recommended_solution=matched_rule.recommendation,
                alternative_explanations=list(matched_rule.alternatives),
                confidence_score=confidence,
            )

        fallback_confidence = round(0.45 + evidence_bonus, 2)
        return RCAResult(
            provider_used="rule_based",
            model_name="causal-rules-v1",
            summary=f"Unhandled {category} failure in '{affected_component}': {message.splitlines()[0][:180]}",
            probable_root_cause=(
                f"Deterministic rule set captured {exc_type or 'an error'} in '{affected_component}', "
                "but no specialized root-cause pattern matched the message signature."
            ),
            confirmed_findings=confirmed,
            ai_hypotheses=[
                {
                    "hypothesis": "Localized logic or environment defect near the deepest application stack frame.",
                    "rationale": "Confirmed by recorded exception traceback without a matching infrastructure failure signature.",
                    "confidence": fallback_confidence,
                }
            ],
            affected_files=affected_files,
            affected_services=services or ["app"],
            possible_consequences=[
                f"Requests invoking component '{affected_component}' may fail until resolved.",
            ],
            recommended_solution=(
                "Inspect the deepest verified source location and surrounding input/state assumptions; "
                "enable local Ollama in Phase 2 for semantic code-level explanation."
            ),
            alternative_explanations=[
                "Upstream data mutation triggered an unhandled edge case.",
                "Environmental state differs between local run and expected configuration.",
            ],
            confidence_score=fallback_confidence,
        )
