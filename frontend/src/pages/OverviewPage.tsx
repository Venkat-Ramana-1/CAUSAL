import { useEffect, useState } from 'react';
import { Activity, AlertTriangle, CheckCircle2, Clock, FolderKanban, ShieldCheck } from 'lucide-react';
import { causalApi } from '../services/api';
import type { OverviewMetrics } from '../types/causal';
import { SeverityBadge, StatusBadge } from '../components/SeverityBadge';

interface OverviewPageProps {
  selectedProjectId: string;
  onInspectIncident: (incidentId: string) => void;
  onNavigateProjects: () => void;
}

export function OverviewPage({
  selectedProjectId,
  onInspectIncident,
  onNavigateProjects,
}: OverviewPageProps) {
  const [data, setData] = useState<OverviewMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    causalApi
      .getOverview(selectedProjectId || undefined)
      .then((res) => {
        if (active) {
          setData(res);
          setError(null);
        }
      })
      .catch((err: Error) => {
        if (active) setError(err.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [selectedProjectId]);

  if (loading) {
    return <div className="py-12 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>Loading overview metrics...</div>;
  }

  if (error) {
    return (
      <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-400">
        Failed to load overview metrics: {error}
      </div>
    );
  }

  if (!data) return null;

  const cards = [
    {
      label: 'Monitored Apps',
      value: String(data.total_projects),
      icon: FolderKanban,
      tone: 'text-sky-400',
    },
    {
      label: 'Active Incidents',
      value: String(data.active_incidents),
      icon: AlertTriangle,
      tone: data.active_incidents > 0 ? 'text-rose-400' : 'text-emerald-400',
    },
    {
      label: 'Resolved Incidents',
      value: String(data.resolved_incidents),
      icon: CheckCircle2,
      tone: 'text-emerald-400',
    },
    {
      label: 'Request Success Rate',
      value: data.request_success_rate !== null ? `${data.request_success_rate}%` : 'No spans yet',
      icon: Activity,
      tone: 'text-cyan-400',
    },
    {
      label: 'Avg Response Time',
      value: data.avg_response_time_ms !== null ? `${data.avg_response_time_ms} ms` : 'N/A',
      icon: Clock,
      tone: 'text-amber-400',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {cards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className="rounded-xl border p-4"
              style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>
                  {card.label}
                </span>
                <Icon className={`h-4 w-4 ${card.tone}`} />
              </div>
              <div className="mt-2 text-2xl font-bold">{card.value}</div>
            </div>
          );
        })}
      </div>

      {data.total_projects === 0 ? (
        <div
          className="rounded-xl border p-8 text-center"
          style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
        >
          <ShieldCheck className="mx-auto h-10 w-10 text-sky-400" />
          <h3 className="mt-3 text-lg font-semibold">No monitored applications registered yet</h3>
          <p className="mx-auto mt-1 max-w-lg text-sm" style={{ color: 'var(--text-secondary)' }}>
            Register a local project to receive a scoped ingestion key, or run the failing Demo Orders script to capture real telemetry and tracebacks.
          </p>
          <button
            type="button"
            onClick={onNavigateProjects}
            className="mt-4 rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white hover:bg-sky-500"
          >
            Register First Project
          </button>
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-3">
          <div
            className="rounded-xl border p-5 lg:col-span-2"
            style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
          >
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-base font-semibold">Recent Incidents</h3>
              <span className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                {data.total_events} events ingested ({data.error_events} failure events)
              </span>
            </div>

            {data.recent_incidents.length === 0 ? (
              <p className="py-6 text-sm" style={{ color: 'var(--text-secondary)' }}>
                No failure incidents detected yet.
              </p>
            ) : (
              <div className="space-y-2.5">
                {data.recent_incidents.map((inc) => (
                  <button
                    key={inc.id}
                    type="button"
                    onClick={() => onInspectIncident(inc.id)}
                    className="flex w-full items-center justify-between rounded-lg border px-3.5 py-2.5 text-left transition hover:border-sky-500/50"
                    style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
                  >
                    <div className="min-w-0 pr-4">
                      <div className="truncate text-sm font-medium">{inc.title}</div>
                      <div className="mt-0.5 text-xs" style={{ color: 'var(--text-secondary)' }}>
                        {inc.affected_component} • {inc.category} • {inc.occurrence_count}x
                      </div>
                    </div>
                    <div className="flex shrink-0 items-center gap-2">
                      <SeverityBadge severity={inc.severity} />
                      <StatusBadge status={inc.status} />
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div
            className="rounded-xl border p-5"
            style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
          >
            <h3 className="mb-4 text-base font-semibold">Recent Root Cause Analyses</h3>
            {data.recent_reports.length === 0 ? (
              <p className="py-6 text-sm" style={{ color: 'var(--text-secondary)' }}>
                Select an incident in Root Cause Analysis to generate an evidence-backed report.
              </p>
            ) : (
              <div className="space-y-3">
                {data.recent_reports.map((rep) => (
                  <button
                    key={rep.id}
                    type="button"
                    onClick={() => onInspectIncident(rep.incident_id)}
                    className="block w-full rounded-lg border p-3 text-left hover:border-sky-500/50"
                    style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
                  >
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-mono text-sky-400">{rep.provider_used}</span>
                      <span className="font-semibold">
                        Confidence {Math.round(rep.confidence_score * 100)}%
                      </span>
                    </div>
                    <p className="mt-1.5 line-clamp-2 text-xs font-medium">{rep.summary}</p>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
