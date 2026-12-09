"""Deterministic secret scrubbing for logs, stack traces, and JSON telemetry."""

import re
from typing import Any

REDACTED = "[REDACTED]"

_SECRET_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE), rf"\1{REDACTED}"),
    (re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"), REDACTED),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), REDACTED),
    (re.compile(r"\bsk-[A-Za-z0-9\-_]{16,}\b"), REDACTED),
    (re.compile(r"\bAIza[0-9A-Za-z\-_]{25,}\b"), REDACTED),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), REDACTED),
    (re.compile(r"\bcausal_proj_[A-Za-z0-9\-_]{12,}\b"), REDACTED),
    (
        re.compile(r"([a-zA-Z][a-zA-Z0-9+.\-]*://[^:\s/@]+:)([^@\s/]+)(@)"),
        rf"\1{REDACTED}\3",
    ),
    (
        re.compile(
            r"(\b(?:password|passwd|pwd|secret|api_key|apikey|token|access_token|auth_token|private_key)\b\s*[:=]\s*['\"]?)([^\s'\",;}{]+)",
            re.IGNORECASE,
        ),
        rf"\1{REDACTED}",
    ),
)

_SENSITIVE_KEY_SUBSTRINGS = (
    "password",
    "passwd",
    "secret",
    "token",
    "api_key",
    "apikey",
    "authorization",
    "cookie",
    "private_key",
    "credential",
)


def redact_text(value: str) -> tuple[str, int]:
    """Scrub secret patterns from plain text and return (sanitized_text, hit_count)."""
    if not value:
        return value, 0

    hits = 0
    cleaned = value
    for pattern, replacement in _SECRET_PATTERNS:
        cleaned, count = pattern.subn(replacement, cleaned)
        hits += count
    return cleaned, hits


def redact_value(value: Any, key_name: str = "") -> tuple[Any, int]:
    """Recursively scrub secrets from nested dictionaries, lists, and strings."""
    lowered = key_name.lower()
    if lowered and any(marker in lowered for marker in _SENSITIVE_KEY_SUBSTRINGS):
        if value not in (None, "", REDACTED):
            return REDACTED, 1
        return value, 0

    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, list):
        total = 0
        out = []
        for item in value:
            clean_item, count = redact_value(item)
            out.append(clean_item)
            total += count
        return out, total
    if isinstance(value, dict):
        total = 0
        out_dict: dict[str, Any] = {}
        for k, v in value.items():
            clean_v, count = redact_value(v, key_name=str(k))
            out_dict[str(k)] = clean_v
            total += count
        return out_dict, total
    return value, 0
