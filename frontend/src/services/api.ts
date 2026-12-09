import type {
  HealthInfo,
  Incident,
  IncidentDetail,
  IncidentStatus,
  OverviewMetrics,
  Project,
  ProjectCreated,
  RootCauseReport,
  TelemetryEvent,
} from '../types/causal';

const API_BASE = '/api/v1';

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const errBody = await response.json();
      if (typeof errBody?.detail === 'string') {
        detail = errBody.detail;
      }
    } catch {
      // keep status text fallback
    }
    throw new Error(detail);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}

export const causalApi = {
  getHealth: () => requestJson<HealthInfo>('/health'),

  getOverview: (projectId?: string) => {
    const query = projectId ? `?project_id=${encodeURIComponent(projectId)}` : '';
    return requestJson<OverviewMetrics>(`/overview${query}`);
  },

  listProjects: () => requestJson<Project[]>('/projects'),

  createProject: (body: { name: string; description: string; workspace_path?: string }) =>
    requestJson<ProjectCreated>('/projects', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  rotateProjectKey: (projectId: string) =>
    requestJson<ProjectCreated>(`/projects/${encodeURIComponent(projectId)}/rotate-key`, {
      method: 'POST',
    }),

  deleteProject: (projectId: string) =>
    requestJson<void>(`/projects/${encodeURIComponent(projectId)}`, {
      method: 'DELETE',
    }),

  listEvents: (params: {
    projectId?: string;
    severity?: string;
    category?: string;
    search?: string;
    limit?: number;
  }) => {
    const qs = new URLSearchParams();
    if (params.projectId) qs.set('project_id', params.projectId);
    if (params.severity) qs.set('severity', params.severity);
    if (params.category) qs.set('category', params.category);
    if (params.search) qs.set('search', params.search);
    qs.set('limit', String(params.limit ?? 80));
    return requestJson<TelemetryEvent[]>(`/telemetry/events?${qs.toString()}`);
  },

  purgeProjectEvents: (projectId: string) =>
    requestJson<{ deleted: number }>(
      `/telemetry/events?project_id=${encodeURIComponent(projectId)}`,
      { method: 'DELETE' }
    ),

  listIncidents: (projectId?: string, status?: string) => {
    const qs = new URLSearchParams();
    if (projectId) qs.set('project_id', projectId);
    if (status) qs.set('status', status);
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return requestJson<Incident[]>(`/incidents${suffix}`);
  },

  getIncidentDetail: (incidentId: string) =>
    requestJson<IncidentDetail>(`/incidents/${encodeURIComponent(incidentId)}`),

  updateIncidentStatus: (incidentId: string, status: IncidentStatus) =>
    requestJson<Incident>(`/incidents/${encodeURIComponent(incidentId)}`, {
      method: 'PATCH',
      body: JSON.stringify({ status }),
    }),

  analyzeIncident: (incidentId: string) =>
    requestJson<RootCauseReport>(`/incidents/${encodeURIComponent(incidentId)}/analyze`, {
      method: 'POST',
    }),
};
