import { useEffect, useState } from 'react';
import { Search } from 'lucide-react';
import { causalApi } from '../services/api';
import type { TelemetryEvent } from '../types/causal';
import { SeverityBadge } from '../components/SeverityBadge';

interface ErrorExplorerPageProps {
  selectedProjectId: string;
}

export function ErrorExplorerPage({ selectedProjectId }: ErrorExplorerPageProps) {
  const [events, setEvents] = useState<TelemetryEvent[]>([]);
  const [selectedEvent, setSelectedEvent] = useState<TelemetryEvent | null>(null);
  const [search, setSearch] = useState('');
  const [severity, setSeverity] = useState('');
  const [category, setCategory] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    causalApi
      .listEvents({
        projectId: selectedProjectId || undefined,
        severity: severity || undefined,
        category: category || undefined,
        search: search || undefined,
      })
      .then((res) => {
        if (active) {
          setEvents(res);
          setSelectedEvent((prev) => (prev ? res.find((e) => e.id === prev.id) ?? res[0] ?? null : res[0] ?? null));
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
  }, [selectedProjectId, severity, category, search]);

  return (
    <div className="space-y-4">
      <div
        className="flex flex-wrap items-center gap-3 rounded-xl border p-4"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        <div className="relative min-w-[220px] flex-1">
          <Search className="absolute left-3 top-2.5 h-4 w-4" style={{ color: 'var(--text-secondary)' }} />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter messages, components, or exceptions..."
            className="w-full rounded-lg border py-2 pl-9 pr-3 text-sm outline-none focus:border-sky-500"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
          />
        </div>
        <select
          value={severity}
          onChange={(e) => setSeverity(e.target.value)}
          className="rounded-lg border px-3 py-2 text-sm"
          style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
        >
          <option value="">All severities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border px-3 py-2 text-sm"
          style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
        >
          <option value="">All categories</option>
          <option value="database">Database</option>
          <option value="network">Network</option>
          <option value="configuration">Configuration</option>
          <option value="dependency">Dependency</option>
          <option value="memory">Memory</option>
          <option value="performance">Performance</option>
          <option value="runtime">Runtime</option>
        </select>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-400">
          {error}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <div
          className="rounded-xl border p-4"
          style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
        >
          {loading ? (
            <p className="py-8 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>Loading events...</p>
          ) : events.length === 0 ? (
            <p className="py-8 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>No telemetry events match current filters.</p>
          ) : (
            <div className="space-y-2">
              {events.map((ev) => (
                <button
                  key={ev.id}
                  type="button"
                  onClick={() => setSelectedEvent(ev)}
                  className={`block w-full rounded-lg border p-3 text-left transition ${
                    selectedEvent?.id === ev.id ? 'border-sky-500' : ''
                  }`}
                  style={{ backgroundColor: 'var(--bg-elevated)', borderColor: selectedEvent?.id === ev.id ? '#0ea5e9' : 'var(--border-subtle)' }}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="truncate text-xs font-semibold">
                      {ev.exception_type || ev.event_type} • {ev.component_name}
                    </span>
                    <SeverityBadge severity={ev.severity} />
                  </div>
                  <p className="mt-1 truncate text-xs" style={{ color: 'var(--text-secondary)' }}>
                    {ev.message}
                  </p>
                </button>
              ))}
            </div>
          )}
        </div>

        <div
          className="rounded-xl border p-5"
          style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
        >
          {!selectedEvent ? (
            <p className="py-8 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
              Select an event to inspect its stack trace and redacted attributes.
            </p>
          ) : (
            <div className="space-y-4">
              <div>
                <div className="flex items-center justify-between">
                  <h4 className="font-semibold">{selectedEvent.exception_type || selectedEvent.event_type}</h4>
                  <SeverityBadge severity={selectedEvent.severity} />
                </div>
                <p className="mt-1 font-mono text-xs" style={{ color: 'var(--text-secondary)' }}>
                  service={selectedEvent.service_name} • category={selectedEvent.category} • redactions={selectedEvent.redaction_count}
                </p>
                <p className="mt-2 rounded-lg border p-3 font-mono text-xs" style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}>
                  {selectedEvent.message}
                </p>
              </div>

              {selectedEvent.stack_frames.length > 0 && (
                <div>
                  <h5 className="mb-2 text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>
                    Stack Frames
                  </h5>
                  <div className="space-y-1.5 font-mono text-xs">
                    {selectedEvent.stack_frames.map((frame, i) => (
                      <div
                        key={`${frame.filename}-${frame.lineno}-${i}`}
                        className="rounded border px-3 py-1.5"
                        style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
                      >
                        <div>
                          {frame.filename}:{frame.lineno} in <span className="text-sky-400">{frame.function}</span>
                        </div>
                        {frame.code_line && (
                          <div className="mt-0.5 text-[11px]" style={{ color: 'var(--text-secondary)' }}>
                            {frame.code_line}
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div>
                <h5 className="mb-2 text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>
                  Attributes
                </h5>
                <pre
                  className="overflow-x-auto rounded-lg border p-3 font-mono text-xs"
                  style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
                >
                  {JSON.stringify(selectedEvent.attributes, null, 2)}
                </pre>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
