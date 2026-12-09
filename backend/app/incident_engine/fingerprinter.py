"""Incident fingerprinting and deduplication logic."""

import hashlib
import re
from pathlib import Path
from typing import Any

_UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.IGNORECASE)
_HEX_RE = re.compile(r"\b0x[0-9a-f]+\b", re.IGNORECASE)
_NUM_RE = re.compile(r"\b\d+\b")
_WS_RE = re.compile(r"\s+")


def normalize_message(message: str) -> str:
    """Normalize transient identifiers in error messages for stable incident grouping."""
    normalized = _UUID_RE.sub("<UUID>", message)
    normalized = _HEX_RE.sub("<HEX>", normalized)
    normalized = _NUM_RE.sub("<N>", normalized)
    normalized = _WS_RE.sub(" ", normalized).strip()
    return normalized[:240]


def select_primary_frame(stack_frames: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Pick the deepest non-stdlib/non-site-packages stack frame when available."""
    if not stack_frames:
        return None
    for frame in reversed(stack_frames):
        filename = str(frame.get("filename", ""))
        lowered = filename.lower().replace("\\", "/")
        if "site-packages" not in lowered and "/lib/python" not in lowered and "<" not in lowered:
            return frame
    return stack_frames[-1]


def compute_fingerprint(
    *,
    category: str,
    component_name: str,
    exception_type: str | None,
    message: str,
    stack_frames: list[dict[str, Any]],
) -> str:
    """Compute a deterministic SHA-256 fingerprint for incident deduplication."""
    primary_frame = select_primary_frame(stack_frames)
    frame_sig = ""
    if primary_frame:
        frame_name = Path(str(primary_frame.get("filename", ""))).name
        func = str(primary_frame.get("function", ""))
        frame_sig = f"{frame_name}:{func}"

    seed = "|".join(
        [
            category,
            component_name.lower(),
            (exception_type or "Error").strip(),
            frame_sig,
            normalize_message(message),
        ]
    )
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()


def should_create_incident(
    *,
    event_type: str,
    severity: str,
    exception_type: str | None,
    attributes: dict[str, Any],
) -> bool:
    """Return True when an event represents an actionable failure rather than healthy telemetry."""
    if event_type == "exception" or exception_type:
        return True
    if severity in ("critical", "high"):
        return True
    status_code = attributes.get("http_status") or attributes.get("status_code")
    try:
        if status_code is not None and int(status_code) >= 500:
            return True
    except (TypeError, ValueError):
        pass
    return False


def build_incident_title(
    *,
    exception_type: str | None,
    message: str,
    component_name: str,
) -> str:
    """Generate a concise human-readable incident title."""
    first_line = message.splitlines()[0].strip() if message else "Application failure"
    prefix = f"{exception_type}: " if exception_type else f"[{component_name}] "
    raw = f"{prefix}{first_line}"
    return raw[:237] + "..." if len(raw) > 240 else raw
