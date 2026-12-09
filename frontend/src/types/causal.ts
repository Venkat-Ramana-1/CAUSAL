export type Severity = 'critical' | 'high' | 'medium' | 'low';
export type IncidentStatus = 'open' | 'investigating' | 'repaired' | 'resolved';

export interface Project {
  id: string;
  name: string;
  slug: string;
  description: string;
  workspace_path: string | null;
  api_key_prefix: string;
  retention_days: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectCreated extends Project {
  api_key: string;
}

export interface StackFrame {
  filename: string;
  function: string;
  lineno: number;
  code_line?: string | null;
}

export interface TelemetryEvent {
  id: string;
  project_id: string;
  incident_id: string | null;
  event_type: string;
  severity: Severity;
  category: string;
  service_name: string;
  component_name: string;
  trace_id: string | null;
  span_id: string | null;
  parent_span_id: string | null;
  duration_ms: number | null;
  timestamp: string;
  message: string;
  exception_type: string | null;
  stack_frames: StackFrame[];
  attributes: Record<string, unknown>;
  fingerprint: string | null;
  redaction_count: number;
  created_at: string;
}

export interface ConfirmedFinding {
  fact: string;
  evidence_type: string;
  evidence_ref: string;
}

export interface AIHypothesis {
  hypothesis: string;
  rationale: string;
  confidence: number;
}

export interface SnippetLine {
  line: number;
  code: string;
  is_target: boolean;
}

export interface AffectedFileSnippet {
  file_path: string;
  function: string;
  line_number: number;
  snippet: SnippetLine[];
}

export interface RootCauseReport {
  id: string;
  incident_id: string;
  provider_used: string;
  model_name: string;
  summary: string;
  probable_root_cause: string;
  confirmed_findings: ConfirmedFinding[];
  ai_hypotheses: AIHypothesis[];
  affected_files: AffectedFileSnippet[];
  affected_services: string[];
  possible_consequences: string[];
  recommended_solution: string;
  alternative_explanations: string[];
  confidence_score: number;
  created_at: string;
}

export interface Incident {
  id: string;
  project_id: string;
  fingerprint: string;
  title: string;
  severity: Severity;
  category: string;
  status: IncidentStatus;
  affected_component: string;
  occurrence_count: number;
  first_seen: string;
  last_seen: string;
  created_at: string;
  updated_at: string;
}

export interface IncidentDetail extends Incident {
  events: TelemetryEvent[];
  reports: RootCauseReport[];
}

export interface OverviewMetrics {
  total_projects: number;
  active_incidents: number;
  resolved_incidents: number;
  total_events: number;
  error_events: number;
  request_success_rate: number | null;
  avg_response_time_ms: number | null;
  severity_breakdown: Record<string, number>;
  category_breakdown: Record<string, number>;
  recent_incidents: Incident[];
  recent_reports: RootCauseReport[];
}

export interface HealthInfo {
  status: string;
  app_name: string;
  version: string;
  database_ok: boolean;
  ai_provider: string;
  projects_count: number;
  incidents_count: number;
  events_count: number;
}

export interface LiveStreamMessage {
  kind: 'telemetry_event' | 'incident_created' | 'incident_updated' | 'rca_generated';
  payload: Record<string, unknown>;
}
