"""Aggregated dashboard overview metrics computed from real SQLite data."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.models import Incident, Project, RootCauseReport, TelemetryEvent
from app.core.schemas import OverviewMetricsOut

router = APIRouter(prefix="/overview", tags=["overview"])


@router.get("", response_model=OverviewMetricsOut)
async def get_overview(
    project_id: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> OverviewMetricsOut:
    """Return real overview counts, rates, latencies, recent incidents, and RCA reports."""
    total_projects = (await db.execute(select(func.count(Project.id)))).scalar_one()

    inc_filter = Incident.project_id == project_id if project_id else True
    ev_filter = TelemetryEvent.project_id == project_id if project_id else True

    active_incidents = (
        await db.execute(
            select(func.count(Incident.id)).where(inc_filter, Incident.status != "resolved")
        )
    ).scalar_one()

    resolved_incidents = (
        await db.execute(
            select(func.count(Incident.id)).where(inc_filter, Incident.status == "resolved")
        )
    ).scalar_one()

    total_events = (
        await db.execute(select(func.count(TelemetryEvent.id)).where(ev_filter))
    ).scalar_one()

    error_events = (
        await db.execute(
            select(func.count(TelemetryEvent.id)).where(
                ev_filter, TelemetryEvent.incident_id.is_not(None)
            )
        )
    ).scalar_one()

    avg_duration = (
        await db.execute(
            select(func.avg(TelemetryEvent.duration_ms)).where(
                ev_filter, TelemetryEvent.duration_ms.is_not(None)
            )
        )
    ).scalar_one()

    success_rate: float | None = None
    if total_events > 0:
        success_rate = round(((total_events - error_events) / total_events) * 100.0, 2)

    sev_rows = (
        await db.execute(
            select(Incident.severity, func.count(Incident.id))
            .where(inc_filter)
            .group_by(Incident.severity)
        )
    ).all()
    severity_breakdown = {str(row[0]): int(row[1]) for row in sev_rows}

    cat_rows = (
        await db.execute(
            select(Incident.category, func.count(Incident.id))
            .where(inc_filter)
            .group_by(Incident.category)
        )
    ).all()
    category_breakdown = {str(row[0]): int(row[1]) for row in cat_rows}

    recent_incidents = list(
        (
            await db.execute(
                select(Incident)
                .where(inc_filter)
                .order_by(desc(Incident.last_seen))
                .limit(8)
            )
        )
        .scalars()
        .all()
    )

    rep_stmt = select(RootCauseReport).join(Incident, RootCauseReport.incident_id == Incident.id)
    if project_id:
        rep_stmt = rep_stmt.where(Incident.project_id == project_id)
    recent_reports = list(
        (await db.execute(rep_stmt.order_by(desc(RootCauseReport.created_at)).limit(5)))
        .scalars()
        .all()
    )

    return OverviewMetricsOut(
        total_projects=total_projects,
        active_incidents=active_incidents,
        resolved_incidents=resolved_incidents,
        total_events=total_events,
        error_events=error_events,
        request_success_rate=success_rate,
        avg_response_time_ms=round(float(avg_duration), 2) if avg_duration is not None else None,
        severity_breakdown=severity_breakdown,
        category_breakdown=category_breakdown,
        recent_incidents=recent_incidents,
        recent_reports=recent_reports,
    )
