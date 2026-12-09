"""SQLAlchemy ORM models for CAUSAL Phase 1 MVP."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utc_now() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    """Return compact UUID4 string identifier."""
    return str(uuid4())


class Project(Base):
    """A registered local application or repository monitored by CAUSAL."""

    __tablename__ = "projects"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    workspace_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    api_key_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    api_key_prefix: Mapped[str] = mapped_column(String(20), nullable=False)
    retention_days: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    events: Mapped[list["TelemetryEvent"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )
    incidents: Mapped[list["Incident"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )


class Incident(Base):
    """Grouped failure incident created by fingerprinting related events."""

    __tablename__ = "incidents"
    __table_args__ = (
        Index("ix_incidents_project_fingerprint", "project_id", "fingerprint", unique=True),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    fingerprint: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(240), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), default="medium", nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(40), default="runtime", nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="open", nullable=False, index=True)
    affected_component: Mapped[str] = mapped_column(String(160), default="unknown", nullable=False)
    occurrence_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    first_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    last_seen: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    project: Mapped["Project"] = relationship(back_populates="incidents")
    events: Mapped[list["TelemetryEvent"]] = relationship(back_populates="incident")
    reports: Mapped[list["RootCauseReport"]] = relationship(
        back_populates="incident", cascade="all, delete-orphan"
    )


class TelemetryEvent(Base):
    """Sanitized runtime error, log, span, or metric ingested from an instrumented app."""

    __tablename__ = "telemetry_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    project_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    incident_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("incidents.id", ondelete="SET NULL"), nullable=True, index=True
    )
    event_type: Mapped[str] = mapped_column(String(24), default="exception", nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), default="medium", nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(40), default="runtime", nullable=False, index=True)
    service_name: Mapped[str] = mapped_column(String(120), default="app", nullable=False)
    component_name: Mapped[str] = mapped_column(String(160), default="unknown", nullable=False)
    trace_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    span_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    parent_span_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    duration_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False, index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    exception_type: Mapped[str | None] = mapped_column(String(160), nullable=True)
    stack_frames: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    attributes: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    redaction_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="events")
    incident: Mapped["Incident | None"] = relationship(back_populates="events")


class RootCauseReport(Base):
    """Structured diagnostic analysis explicitly separating facts from hypotheses."""

    __tablename__ = "root_cause_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    incident_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    provider_used: Mapped[str] = mapped_column(String(40), default="rule_based", nullable=False)
    model_name: Mapped[str] = mapped_column(String(80), default="causal-rules-v1", nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    probable_root_cause: Mapped[str] = mapped_column(Text, nullable=False)
    confirmed_findings: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    ai_hypotheses: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    affected_files: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    affected_services: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    possible_consequences: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    recommended_solution: Mapped[str] = mapped_column(Text, nullable=False)
    alternative_explanations: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    incident: Mapped["Incident"] = relationship(back_populates="reports")


class AuditLog(Base):
    """Persistent audit log for security-relevant user and platform actions."""

    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    actor: Mapped[str] = mapped_column(String(80), default="local_user", nullable=False)
    action: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    target: Mapped[str] = mapped_column(String(240), nullable=False)
    details: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
