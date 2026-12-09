import { useEffect, useState } from 'react';
import { BrainCircuit, CheckCircle2, FileCode2, Lightbulb, Sparkles } from 'lucide-react';
import { causalApi } from '../services/api';
import type { Incident, IncidentDetail, IncidentStatus } from '../types/causal';
import { SeverityBadge, StatusBadge } from '../components/SeverityBadge';

interface RootCausePageProps {
  selectedProjectId: string;
  initialIncidentId?: string | null;
}

export function RootCausePage({ selectedProjectId, initialIncidentId }: RootCausePageProps) {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(initialIncidentId ?? null);
  const [detail, setDetail] = useState<IncidentDetail | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    causalApi
      .listIncidents(selectedProjectId || undefined)
      .then((list) => {
        setIncidents(list);
        if (initialIncidentId && list.some((i) => i.id === initialIncidentId)) {
          setSelectedId(initialIncidentId);
        } else if (list.length > 0 && !selectedId) {
          setSelectedId(list[0].id);
        }
      })
      .catch((err: Error) => setError(err.message));
  }, [selectedProjectId, initialIncidentId]);

  useEffect(() => {
    if (!selectedId) {
      setDetail(null);
      return;
    }
    causalApi
      .getIncidentDetail(selectedId)
      .then((res) => {
        setDetail(res);
        setError(null);
      })
      .catch((err: Error) => setError(err.message));
  }, [selectedId]);

  const handleAnalyze = async () => {
    if (!selectedId) return;
    setAnalyzing(true);
    setError(null);
    try {
      await causalApi.analyzeIncident(selectedId);
      const refreshed = await causalApi.getIncidentDetail(selectedId);
      setDetail(refreshed);
      const refreshedList = await causalApi.listIncidents(selectedProjectId || undefined);
      setIncidents(refreshedList);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleStatusChange = async (status: IncidentStatus) => {
    if (!selectedId) return;
    try {
      await causalApi.updateIncidentStatus(selectedId, status);
      const refreshed = await causalApi.getIncidentDetail(selectedId);
      setDetail(refreshed);
      setIncidents((prev) => prev.map((i) => (i.id === selectedId ? { ...i, status } : i)));
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const latestReport = detail?.reports?.[0] ?? null;

  return (
    <div className="space-y-4">
      {error && (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-400">
          {error}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div
          className="rounded-xl border p-4"
          style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
        >
          <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>
            Incidents ({incidents.length})
          </h3>
          {incidents.length === 0 ? (
            <p className="py-6 text-sm" style={{ color: 'var(--text-secondary)' }}>
              No incidents recorded yet.
            </p>
          ) : (
            <div className="space-y-2">
              {incidents.map((inc) => (
                <button
                  key={inc.id}
                  type="button"
                  onClick={() => setSelectedId(inc.id)}
                  className="block w-full rounded-lg border p-3 text-left transition"
                  style={{
                    backgroundColor: 'var(--bg-elevated)',
                    borderColor: selectedId === inc.id ? '#0ea5e9' : 'var(--border-subtle)',
                  }}
                >
                  <div className="flex items-center justify-between gap-2">
                    <SeverityBadge severity={inc.severity} />
                    <StatusBadge status={inc.status} />
                  </div>
                  <div className="mt-2 line-clamp-2 text-xs font-medium">{inc.title}</div>
                  <div className="mt-1 text-[11px]" style={{ color: 'var(--text-secondary)' }}>
                    {inc.affected_component} • {inc.occurrence_count}x
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-4 lg:col-span-2">
          {!detail ? (
            <div
              className="rounded-xl border p-8 text-center text-sm"
              style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)', color: 'var(--text-secondary)' }}
            >
              Select an incident to inspect telemetry evidence and generate a Root Cause Analysis.
            </div>
          ) : (
            <>
              <div
                className="rounded-xl border p-5"
                style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
              >
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <SeverityBadge severity={detail.severity} />
                      <StatusBadge status={detail.status} />
                      <span className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                        {detail.occurrence_count} occurrences
                      </span>
                    </div>
                    <h2 className="mt-2 text-lg font-semibold">{detail.title}</h2>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <select
                      value={detail.status}
                      onChange={(e) => handleStatusChange(e.target.value as IncidentStatus)}
                      className="rounded-lg border px-2.5 py-1.5 text-xs"
                      style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
                    >
                      <option value="open">Open</option>
                      <option value="investigating">Investigating</option>
                      <option value="repaired">Repaired</option>
                      <option value="resolved">Resolved</option>
                    </select>
                    <button
                      type="button"
                      onClick={handleAnalyze}
                      disabled={analyzing}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-sky-600 px-3.5 py-1.5 text-xs font-medium text-white hover:bg-sky-500 disabled:opacity-50"
                    >
                      <BrainCircuit className="h-4 w-4" />
                      {analyzing ? 'Analyzing...' : 'Run Rule-Based RCA'}
                    </button>
                  </div>
                </div>
              </div>

              {latestReport ? (
                <div className="space-y-4">
                  <div
                    className="rounded-xl border p-5"
                    style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="inline-flex items-center gap-1.5 rounded bg-sky-500/15 px-2.5 py-1 font-mono text-xs text-sky-400">
                        <Sparkles className="h-3.5 w-3.5" />
                        {latestReport.provider_used} ({latestReport.model_name})
                      </span>
                      <span className="text-sm font-semibold">
                        Confidence: {Math.round(latestReport.confidence_score * 100)}%
                      </span>
                    </div>
                    <h3 className="mt-3 text-base font-semibold">Probable Root Cause</h3>
                    <p className="mt-1 text-sm">{latestReport.probable_root_cause}</p>

                    <h4 className="mt-4 text-sm font-semibold">Recommended Solution</h4>
                    <p className="mt-1 text-sm" style={{ color: 'var(--text-secondary)' }}>
                      {latestReport.recommended_solution}
                    </p>
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    <div
                      className="rounded-xl border p-4"
                      style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
                    >
                      <h4 className="flex items-center gap-2 text-sm font-semibold text-emerald-400">
                        <CheckCircle2 className="h-4 w-4" />
                        Confirmed Empirical Findings
                      </h4>
                      <ul className="mt-3 space-y-2 text-xs">
                        {latestReport.confirmed_findings.map((item, idx) => (
                          <li
                            key={idx}
                            className="rounded-lg border p-2.5"
                            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
                          >
                            <div>{item.fact}</div>
                            <div className="mt-1 font-mono text-[11px] text-emerald-400">
                              [{item.evidence_type}] {item.evidence_ref}
                            </div>
                          </li>
                        ))}
                      </ul>
                    </div>

                    <div
                      className="rounded-xl border p-4"
                      style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
                    >
                      <h4 className="flex items-center gap-2 text-sm font-semibold text-amber-400">
                        <Lightbulb className="h-4 w-4" />
                        Diagnostic Hypotheses (Unconfirmed)
                      </h4>
                      <ul className="mt-3 space-y-2 text-xs">
                        {latestReport.ai_hypotheses.map((hyp, idx) => (
                          <li
                            key={idx}
                            className="rounded-lg border p-2.5"
                            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
                          >
                            <div className="font-medium">{hyp.hypothesis}</div>
                            <div className="mt-1" style={{ color: 'var(--text-secondary)' }}>
                              {hyp.rationale}
                            </div>
                          </li>
                        ))}
                      </ul>
                      {latestReport.alternative_explanations.length > 0 && (
                        <div className="mt-3 text-xs" style={{ color: 'var(--text-secondary)' }}>
                          <span className="font-semibold">Alternative explanations:</span>
                          <ul className="mt-1 list-disc pl-4">
                            {latestReport.alternative_explanations.map((alt, i) => (
                              <li key={i}>{alt}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>

                  {latestReport.affected_files.length > 0 && (
                    <div
                      className="rounded-xl border p-4"
                      style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
                    >
                      <h4 className="mb-3 flex items-center gap-2 text-sm font-semibold">
                        <FileCode2 className="h-4 w-4 text-sky-400" />
                        Affected Source Locations
                      </h4>
                      <div className="space-y-3">
                        {latestReport.affected_files.map((af, idx) => (
                          <div key={idx} className="rounded-lg border p-3" style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}>
                            <div className="font-mono text-xs font-semibold">
                              {af.file_path}:{af.line_number} ({af.function})
                            </div>
                            {af.snippet.length > 0 && (
                              <pre className="mt-2 overflow-x-auto font-mono text-xs">
                                {af.snippet.map((ln) => (
                                  <div
                                    key={ln.line}
                                    className={ln.is_target ? 'bg-rose-500/20 text-rose-300' : ''}
                                  >
                                    {String(ln.line).padStart(4, ' ')} | {ln.code}
                                  </div>
                                ))}
                              </pre>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div
                  className="rounded-xl border p-6 text-sm"
                  style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)', color: 'var(--text-secondary)' }}
                >
                  Click <strong>Run Rule-Based RCA</strong> above to analyze stack traces and source lines for this incident.
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
