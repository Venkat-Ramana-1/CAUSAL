"""Pydantic v2 request and response schemas for CAUSAL API."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


SeverityLevel = Literal["critical", "high", "medium", "low"]
EventType = Literal["log", "exception", "span", "metric", "custom"]
IncidentStatus = Literal["open", "investigating", "repaired", "resolved"]


class StackFrameIn(BaseModel):
    """Single stack frame reported inside an error payload."""

    filename: str = Field(..., min_length=1, max_length=512)
    function: str = Field(default="<module>", max_length=200)
    lineno: int = Field(default=0, ge=0, le=1_000_000)
    code_line: str | None = Field(default=None, max_length=1000)


class ProjectCreate(BaseModel):
    """Payload to register a monitored local project."""

    name: str = Field(..., min_length=2, max_length=120)
    description: str = Field(default="", max_length=1000)
    workspace_path: str | None = Field(default=None, max_length=512)
    retention_days: int = Field(default=30, ge=1, le=365)


class ProjectOut(BaseModel):
    """Public project metadata returned by API."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    slug: str
    description: str
    workspace_path: str | None
    api_key_prefix: str
    retention_days: int
    created_at: datetime
    updated_at: datetime


class ProjectCreatedOut(ProjectOut):
    """Includes the plaintext ingestion key returned once at creation/rotation."""

    api_key: str


class TelemetryEventIn(BaseModel):
    """Single incoming telemetry event from an instrumented app or SDK."""

    event_type: EventType = "exception"
    severity: SeverityLevel | None = None
    category: str | None = Field(default=None, max_length=40)
    service_name: str = Field(default="app", min_length=1, max_length=120)
    component_name: str = Field(default="unknown", min_length=1, max_length=160)
    trace_id: str | None = Field(default=None, max_length=64)
    span_id: str | None = Field(default=None, max_length=64)
    parent_span_id: str | None = Field(default=None, max_length=64)
    duration_ms: float | None = Field(default=None, ge=0.0, le=86_400_000.0)
    timestamp: datetime | None = None
    message: str = Field(..., min_length=1, max_length=20_000)
    exception_type: str | None = Field(default=None, max_length=160)
    stack_frames: list[StackFrameIn] = Field(default_factory=list, max_length=80)
    attributes: dict[str, Any] = Field(default_factory=dict)


class TelemetryBatchIn(BaseModel):
    """Batch ingestion payload accepting up to 100 events per request."""

    events: list[TelemetryEventIn] = Field(..., min_length=1, max_length=100)


class TelemetryEventOut(BaseModel):
    """Persisted telemetry event representation."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    incident_id: str | None
    event_type: str
    severity: str
    category: str
    service_name: str
    component_name: str
    trace_id: str | None
    span_id: str | None
    parent_span_id: str | None
    duration_ms: float | None
    timestamp: datetime
    message: str
    exception_type: str | None
    stack_frames: list[dict[str, Any]]
    attributes: dict[str, Any]
    fingerprint: str | None
    redaction_count: int
    created_at: datetime


class IngestResultOut(BaseModel):
    """Summary of an ingestion request."""

    accepted: int
    incidents_created: int
    incidents_updated: int
    redactions_applied: int
    event_ids: list[str]
    incident_ids: list[str]


class ConfirmedFinding(BaseModel):
    """Empirical fact verified directly from telemetry or source files."""

    fact: str
    evidence_type: Literal["telemetry", "stack_trace", "source_code", "database_signal"]
    evidence_ref: str


class AIHypothesis(BaseModel):
    """Diagnostic hypothesis clearly distinguished from confirmed facts."""

    hypothesis: str
    rationale: str
    confidence: float = Field(..., ge=0.0, le=1.0)


class AffectedFileSnippet(BaseModel):
    """Source location and safe code snippet around a failure frame."""

    file_path: str
    function: str
    line_number: int
    snippet: list[dict[str, Any]] = Field(default_factory=list)


class RootCauseReportOut(BaseModel):
    """Structured root cause analysis report."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    incident_id: str
    provider_used: str
    model_name: str
    summary: str
    probable_root_cause: str
    confirmed_findings: list[ConfirmedFinding]
    ai_hypotheses: list[AIHypothesis]
    affected_files: list[AffectedFileSnippet]
    affected_services: list[str]
    possible_consequences: list[str]
    recommended_solution: str
    alternative_explanations: list[str]
    confidence_score: float
    created_at: datetime


class IncidentOut(BaseModel):
    """Grouped failure incident summary."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: str
    fingerprint: str
    title: str
    severity: str
    category: str
    status: str
    affected_component: str
    occurrence_count: int
    first_seen: datetime
    last_seen: datetime
    created_at: datetime
    updated_at: datetime


class IncidentDetailOut(IncidentOut):
    """Incident detail including linked events and reports."""

    events: list[TelemetryEventOut] = Field(default_factory=list)
    reports: list[RootCauseReportOut] = Field(default_factory=list)


class IncidentStatusUpdate(BaseModel):
    """Status transition payload."""

    status: IncidentStatus


class OverviewMetricsOut(BaseModel):
    """Real aggregated overview metrics computed directly from SQLite storage."""

    total_projects: int
    active_incidents: int
    resolved_incidents: int
    total_events: int
    error_events: int
    request_success_rate: float | None
    avg_response_time_ms: float | None
    severity_breakdown: dict[str, int]
    category_breakdown: dict[str, int]
    recent_incidents: list[IncidentOut]
    recent_reports: list[RootCauseReportOut]


class HealthOut(BaseModel):
    """Service readiness and runtime capability status."""

    status: str
    app_name: str
    version: str
    database_ok: bool
    ai_provider: str
    projects_count: int
    incidents_count: int
    events_count: int
