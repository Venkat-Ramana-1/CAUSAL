import { Pause, Play, Radio, Trash2 } from 'lucide-react';
import { useState } from 'react';
import type { LiveStreamMessage } from '../types/causal';

interface LiveMonitorPageProps {
  wsStatus: 'connected' | 'connecting' | 'disconnected';
  streamEvents: LiveStreamMessage[];
  onClear: () => void;
}

export function LiveMonitorPage({ wsStatus, streamEvents, onClear }: LiveMonitorPageProps) {
  const [paused, setPaused] = useState(false);
  const [snapshot, setSnapshot] = useState<LiveStreamMessage[]>([]);

  const visibleEvents = paused ? snapshot : streamEvents;

  const togglePause = () => {
    if (!paused) {
      setSnapshot(streamEvents);
    }
    setPaused((prev) => !prev);
  };

  return (
    <div className="space-y-4">
      <div
        className="flex flex-wrap items-center justify-between gap-3 rounded-xl border p-4"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        <div className="flex items-center gap-2.5">
          <Radio
            className={`h-4 w-4 ${wsStatus === 'connected' ? 'text-emerald-400' : 'text-amber-400'}`}
          />
          <span className="text-sm font-medium capitalize">WebSocket Stream: {wsStatus}</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={togglePause}
            className="inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium"
            style={{ borderColor: 'var(--border-subtle)' }}
          >
            {paused ? <Play className="h-3.5 w-3.5" /> : <Pause className="h-3.5 w-3.5" />}
            {paused ? 'Resume' : 'Pause'}
          </button>
          <button
            type="button"
            onClick={onClear}
            className="inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium"
            style={{ borderColor: 'var(--border-subtle)' }}
          >
            <Trash2 className="h-3.5 w-3.5" />
            Clear Buffer
          </button>
        </div>
      </div>

      <div
        className="rounded-xl border p-4"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        {visibleEvents.length === 0 ? (
          <div className="py-12 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
            Waiting for real-time telemetry events over <code>/ws/live</code>...
          </div>
        ) : (
          <div className="space-y-2 font-mono text-xs">
            {visibleEvents.map((msg, idx) => (
              <div
                key={`${msg.kind}-${idx}`}
                className="rounded-lg border p-3"
                style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
              >
                <div className="flex items-center justify-between text-sky-400">
                  <span>{msg.kind}</span>
                  <span>{String(msg.payload.timestamp ?? '')}</span>
                </div>
                <pre className="mt-1 overflow-x-auto whitespace-pre-wrap" style={{ color: 'var(--text-primary)' }}>
                  {JSON.stringify(msg.payload, null, 2)}
                </pre>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
