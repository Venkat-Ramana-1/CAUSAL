"""Incident query, status update, and Root Cause Analysis execution endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai_engine.rule_based import RuleBasedRCAAnalyzer
from app.core.database import get_db
from app.core.models import Incident, Project, RootCauseReport, TelemetryEvent
from app.core.schemas import (
    IncidentDetailOut,
    IncidentOut,
    IncidentStatusUpdate,
    RootCauseReportOut,
)
from app.telemetry.ws_hub import live_hub

router = APIRouter(prefix="/incidents", tags=["incidents"])
_rule_analyzer = RuleBasedRCAAnalyzer()


@router.get("", response_model=list[IncidentOut])
async def list_incidents(
    project_id: str | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    severity: str | None = None,
    category: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[Incident]:
    """List grouped incidents ordered by most recently seen."""
    stmt = select(Incident)
    if project_id:
        stmt = stmt.where(Incident.project_id == project_id)
    if status_filter:
        stmt = stmt.where(Incident.status == status_filter)
    if severity:
        stmt = stmt.where(Incident.severity == severity)
    if category:
        stmt = stmt.where(Incident.category == category)

    stmt = stmt.order_by(desc(Incident.last_seen)).offset(offset).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


@router.get("/{incident_id}", response_model=IncidentDetailOut)
async def get_incident_detail(incident_id: str, db: AsyncSession = Depends(get_db)) -> IncidentDetailOut:
    """Return an incident with its linked telemetry events and generated RCA reports."""
    incident = await db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")

    events_res = await db.execute(
        select(TelemetryEvent)
        .where(TelemetryEvent.incident_id == incident_id)
        .order_by(desc(TelemetryEvent.timestamp))
        .limit(50)
    )
    reports_res = await db.execute(
        select(RootCauseReport)
        .where(RootCauseReport.incident_id == incident_id)
        .order_by(desc(RootCauseReport.created_at))
    )

    return IncidentDetailOut(
        id=incident.id,
        project_id=incident.project_id,
        fingerprint=incident.fingerprint,
        title=incident.title,
        severity=incident.severity,
        category=incident.category,
        status=incident.status,
        affected_component=incident.affected_component,
        occurrence_count=incident.occurrence_count,
        first_seen=incident.first_seen,
        last_seen=incident.last_seen,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
        events=list(events_res.scalars().all()),
        reports=list(reports_res.scalars().all()),
    )


@router.patch("/{incident_id}", response_model=IncidentOut)
async def update_incident_status(
    incident_id: str,
    payload: IncidentStatusUpdate,
    db: AsyncSession = Depends(get_db),
) -> Incident:
    """Transition incident status (open, investigating, repaired, resolved)."""
    incident = await db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")

    incident.status = payload.status
    await db.commit()
    await db.refresh(incident)
    await live_hub.broadcast(
        "incident_updated",
        {"id": incident.id, "status": incident.status, "occurrence_count": incident.occurrence_count},
    )
    return incident


@router.post("/{incident_id}/analyze", response_model=RootCauseReportOut, status_code=status.HTTP_201_CREATED)
async def analyze_incident(incident_id: str, db: AsyncSession = Depends(get_db)) -> RootCauseReport:
    """Execute deterministic rule-based RCA on the incident and persist the report."""
    incident = await db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found")

    project = await db.get(Project, incident.project_id)
    events_res = await db.execute(
        select(TelemetryEvent)
        .where(TelemetryEvent.incident_id == incident_id)
        .order_by(desc(TelemetryEvent.timestamp))
        .limit(20)
    )
    events = [
        {
            "id": ev.id,
            "event_type": ev.event_type,
            "severity": ev.severity,
            "category": ev.category,
            "service_name": ev.service_name,
            "component_name": ev.component_name,
            "message": ev.message,
            "exception_type": ev.exception_type,
            "stack_frames": ev.stack_frames,
            "attributes": ev.attributes,
        }
        for ev in events_res.scalars().all()
    ]

    rca = await _rule_analyzer.analyze(
        incident_title=incident.title,
        category=incident.category,
        severity=incident.severity,
        affected_component=incident.affected_component,
        occurrence_count=incident.occurrence_count,
        events=events,
        workspace_path=project.workspace_path if project else None,
    )

    report = RootCauseReport(
        incident_id=incident.id,
        provider_used=rca.provider_used,
        model_name=rca.model_name,
        summary=rca.summary,
        probable_root_cause=rca.probable_root_cause,
        confirmed_findings=rca.confirmed_findings,
        ai_hypotheses=rca.ai_hypotheses,
        affected_files=rca.affected_files,
        affected_services=rca.affected_services,
        possible_consequences=rca.possible_consequences,
        recommended_solution=rca.recommended_solution,
        alternative_explanations=rca.alternative_explanations,
        confidence_score=rca.confidence_score,
    )
    db.add(report)
    if incident.status == "open":
        incident.status = "investigating"
    await db.commit()
    await db.refresh(report)

    await live_hub.broadcast(
        "rca_generated",
        {
            "report_id": report.id,
            "incident_id": incident.id,
            "provider_used": report.provider_used,
            "confidence_score": report.confidence_score,
        },
    )
    return report
