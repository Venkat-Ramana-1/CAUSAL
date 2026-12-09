"""Deterministic classification of telemetry events into severity and failure categories."""

from typing import Any


_CATEGORY_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "database",
        (
            "sqlite",
            "operationalerror",
            "integrityerror",
            "database",
            "sql",
            "postgres",
            "psycopg",
            "no such table",
            "connection pool",
            "deadlock",
            "database is locked",
        ),
    ),
    (
        "dependency",
        ("modulenotfounderror", "importerror", "no module named", "cannot import name"),
    ),
    (
        "configuration",
        ("config", "environment", "env", "missing setting", "validationerror", "improperlyconfigured"),
    ),
    (
        "memory",
        ("memoryerror", "out of memory", "oom", "cannot allocate memory"),
    ),
    (
        "network",
        (
            "timeout",
            "timed out",
            "connectionrefused",
            "connectionerror",
            "connecterror",
            "dns",
            "socket",
            "502",
            "503",
            "504",
            "httpx",
        ),
    ),
    (
        "performance",
        ("slow query", "latency", "deadline exceeded", "high latency"),
    ),
)


def classify_event(
    *,
    event_type: str,
    message: str,
    exception_type: str | None = None,
    explicit_severity: str | None = None,
    explicit_category: str | None = None,
    duration_ms: float | None = None,
    attributes: dict[str, Any] | None = None,
) -> tuple[str, str]:
    """Classify an incoming telemetry event into (severity, category)."""
    attrs = attributes or {}
    haystack = f"{exception_type or ''} {message} {attrs.get('error', '')}".lower()

    category = explicit_category
    if not category:
        category = "runtime"
        for candidate, keywords in _CATEGORY_RULES:
            if any(word in haystack for word in keywords):
                category = candidate
                break
        if category == "runtime" and duration_ms is not None and duration_ms >= 2000.0:
            category = "performance"

    severity = explicit_severity
    if not severity:
        http_status = _safe_int(attrs.get("http_status") or attrs.get("status_code"))
        if any(tok in haystack for tok in ("critical", "fatal", "memoryerror", "unable to open database", "connectionrefused")):
            severity = "critical"
        elif event_type == "exception" or (http_status is not None and http_status >= 500):
            severity = "high"
        elif category in ("database", "network", "configuration", "dependency"):
            severity = "high"
        elif (http_status is not None and http_status >= 400) or (duration_ms is not None and duration_ms >= 2000.0):
            severity = "medium"
        else:
            severity = "low"

    return severity, category


def _safe_int(value: Any) -> int | None:
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None
