"""Audit logging helpers for tracking sensitive platform operations."""

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.models import AuditLog


async def record_audit(
    db: AsyncSession,
    action: str,
    target: str,
    details: dict[str, Any] | None = None,
    actor: str = "local_user",
) -> AuditLog:
    """Persist an immutable audit log record within the current DB transaction."""
    entry = AuditLog(
        actor=actor,
        action=action,
        target=target,
        details=details or {},
    )
    db.add(entry)
    await db.flush()
    return entry
