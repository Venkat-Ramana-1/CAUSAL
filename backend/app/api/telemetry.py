"""Telemetry ingestion and paginated querying endpoints."""

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.audit import record_audit
from app.core.database import get_db
from app.core.models import Project, TelemetryEvent
from app.core.rate_limit import rate_limiter
from app.core.schemas import IngestResultOut, TelemetryBatchIn, TelemetryEventIn, TelemetryEventOut
from app.security.keys import hash_api_key
from app.telemetry.ingestor import ingest_telemetry_events

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


async def _authenticate_ingestion(
    x_causal_key: str | None,
    db: AsyncSession,
    client_host: str,
) -> Project:
    if not x_causal_key or not x_causal_key.startswith("causal_proj_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid X-Causal-Key project ingestion token.",
        )

    rate_limiter.check(f"{client_host}:{x_causal_key[:18]}")
    key_hash = hash_api_key(x_causal_key)
    result = await db.execute(select(Project).where(Project.api_key_hash == key_hash))
    project = result.scalar_one_or_none()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unrecognized project ingestion key.",
        )
    return project


@router.post("/events", response_model=IngestResultOut, status_code=status.HTTP_201_CREATED)
async def ingest_single_or_batch(
    request: Request,
    payload: TelemetryBatchIn | TelemetryEventIn,
    x_causal_key: str | None = Header(default=None, alias="X-Causal-Key"),
    db: AsyncSession = Depends(get_db),
) -> IngestResultOut:
    """Ingest one event or a batch of events using scoped project key authentication."""
    client_host = request.client.host if request.client else "unknown"
    project = await _authenticate_ingestion(x_causal_key, db, client_host)
    items = payload.events if isinstance(payload, TelemetryBatchIn) else [payload]
    return await ingest_telemetry_events(db, project, items)


@router.get("/events", response_model=list[TelemetryEventOut])
async def list_telemetry_events(
    project_id: str | None = None,
    incident_id: str | None = None,
    severity: str | None = None,
    category: str | None = None,
    event_type: str | None = None,
    search: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[TelemetryEvent]:
    """Query paginated, redacted telemetry events with optional filters."""
    stmt = select(TelemetryEvent)
    if project_id:
        stmt = stmt.where(TelemetryEvent.project_id == project_id)
    if incident_id:
        stmt = stmt.where(TelemetryEvent.incident_id == incident_id)
    if severity:
        stmt = stmt.where(TelemetryEvent.severity == severity)
    if category:
        stmt = stmt.where(TelemetryEvent.category == category)
    if event_type:
        stmt = stmt.where(TelemetryEvent.event_type == event_type)
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            TelemetryEvent.message.ilike(pattern)
            | TelemetryEvent.component_name.ilike(pattern)
            | TelemetryEvent.exception_type.ilike(pattern)
        )

    stmt = stmt.order_by(desc(TelemetryEvent.timestamp)).offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.delete("/events", status_code=status.HTTP_200_OK)
async def purge_project_events(
    project_id: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
) -> dict[str, int]:
    """Allow user-controlled purge of stored telemetry events for a specific project."""
    project = await db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    result = await db.execute(select(TelemetryEvent).where(TelemetryEvent.project_id == project_id))
    events = list(result.scalars().all())
    count = len(events)
    for ev in events:
        await db.delete(ev)
    await record_audit(
        db,
        action="telemetry_purge",
        target=f"project:{project_id}",
        details={"deleted_events": count},
    )
    await db.commit()
    return {"deleted": count}
