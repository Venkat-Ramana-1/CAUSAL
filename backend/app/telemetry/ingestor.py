"""Telemetry ingestion pipeline with redaction, classification, and incident grouping."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.analyzer.classifier import classify_event
from app.core.models import Incident, Project, TelemetryEvent, utc_now
from app.core.schemas import IngestResultOut, TelemetryEventIn
from app.incident_engine.fingerprinter import (
    build_incident_title,
    compute_fingerprint,
    should_create_incident,
)
from app.security.redactor import redact_text, redact_value
from app.telemetry.ws_hub import live_hub

_SEVERITY_RANK = {"low": 1, "medium": 2, "high": 3, "critical": 4}


async def ingest_telemetry_events(
    db: AsyncSession,
    project: Project,
    events: list[TelemetryEventIn],
) -> IngestResultOut:
    """Redact, classify, group into incidents, persist, and stream incoming events."""
    created_incidents = 0
    updated_incidents = 0
    total_redactions = 0
    event_ids: list[str] = []
    touched_incident_ids: list[str] = []
    broadcast_queue: list[tuple[str, dict]] = []

    for item in events:
        clean_message, msg_hits = redact_text(item.message)
        clean_attrs, attr_hits = redact_value(item.attributes)

        clean_frames: list[dict] = []
        frame_hits = 0
        for frame in item.stack_frames:
            frame_dict = frame.model_dump()
            if frame_dict.get("code_line"):
                clean_line, line_hits = redact_text(frame_dict["code_line"])
                frame_dict["code_line"] = clean_line
                frame_hits += line_hits
            clean_frames.append(frame_dict)

        item_redactions = msg_hits + attr_hits + frame_hits
        total_redactions += item_redactions

        severity, category = classify_event(
            event_type=item.event_type,
            message=clean_message,
            exception_type=item.exception_type,
            explicit_severity=item.severity,
            explicit_category=item.category,
            duration_ms=item.duration_ms,
            attributes=clean_attrs,
        )

        event_ts = item.timestamp or utc_now()
        if event_ts.tzinfo is None:
            event_ts = event_ts.replace(tzinfo=timezone.utc)

        incident_id: str | None = None
        fingerprint: str | None = None

        if should_create_incident(
            event_type=item.event_type,
            severity=severity,
            exception_type=item.exception_type,
            attributes=clean_attrs,
        ):
            fingerprint = compute_fingerprint(
                category=category,
                component_name=item.component_name,
                exception_type=item.exception_type,
                message=clean_message,
                stack_frames=clean_frames,
            )

            existing_result = await db.execute(
                select(Incident).where(
                    Incident.project_id == project.id,
                    Incident.fingerprint == fingerprint,
                )
            )
            incident = existing_result.scalar_one_or_none()
            if incident is None:
                incident = Incident(
                    project_id=project.id,
                    fingerprint=fingerprint,
                    title=build_incident_title(
                        exception_type=item.exception_type,
                        message=clean_message,
                        component_name=item.component_name,
                    ),
                    severity=severity,
                    category=category,
                    status="open",
                    affected_component=item.component_name,
                    occurrence_count=1,
                    first_seen=event_ts,
                    last_seen=event_ts,
                )
                db.add(incident)
                await db.flush()
                created_incidents += 1
                broadcast_queue.append(
                    (
                        "incident_created",
                        {
                            "id": incident.id,
                            "project_id": project.id,
                            "title": incident.title,
                            "severity": incident.severity,
                            "category": incident.category,
                            "affected_component": incident.affected_component,
                            "occurrence_count": incident.occurrence_count,
                        },
                    )
                )
            else:
                incident.occurrence_count += 1
                incident.last_seen = _max_dt(incident.last_seen, event_ts)
                if _SEVERITY_RANK.get(severity, 0) > _SEVERITY_RANK.get(incident.severity, 0):
                    incident.severity = severity
                if incident.status == "resolved":
                    incident.status = "open"
                updated_incidents += 1
                broadcast_queue.append(
                    (
                        "incident_updated",
                        {
                            "id": incident.id,
                            "occurrence_count": incident.occurrence_count,
                            "severity": incident.severity,
                            "status": incident.status,
                        },
                    )
                )

            incident_id = incident.id
            if incident.id not in touched_incident_ids:
                touched_incident_ids.append(incident.id)

        ev = TelemetryEvent(
            project_id=project.id,
            incident_id=incident_id,
            event_type=item.event_type,
            severity=severity,
            category=category,
            service_name=item.service_name,
            component_name=item.component_name,
            trace_id=item.trace_id,
            span_id=item.span_id,
            parent_span_id=item.parent_span_id,
            duration_ms=item.duration_ms,
            timestamp=event_ts,
            message=clean_message,
            exception_type=item.exception_type,
            stack_frames=clean_frames,
            attributes=clean_attrs,
            fingerprint=fingerprint,
            redaction_count=item_redactions,
        )
        db.add(ev)
        await db.flush()
        event_ids.append(ev.id)

        broadcast_queue.append(
            (
                "telemetry_event",
                {
                    "id": ev.id,
                    "project_id": project.id,
                    "incident_id": ev.incident_id,
                    "event_type": ev.event_type,
                    "severity": ev.severity,
                    "category": ev.category,
                    "service_name": ev.service_name,
                    "component_name": ev.component_name,
                    "message": ev.message[:220],
                    "timestamp": ev.timestamp.isoformat(),
                },
            )
        )

    await db.commit()

    for kind, payload in broadcast_queue:
        await live_hub.broadcast(kind, payload)

    return IngestResultOut(
        accepted=len(event_ids),
        incidents_created=created_incidents,
        incidents_updated=updated_incidents,
        redactions_applied=total_redactions,
        event_ids=event_ids,
        incident_ids=touched_incident_ids,
    )


def _max_dt(a: datetime, b: datetime) -> datetime:
    a_utc = a if a.tzinfo else a.replace(tzinfo=timezone.utc)
    b_utc = b if b.tzinfo else b.replace(tzinfo=timezone.utc)
    return a_utc if a_utc >= b_utc else b_utc
