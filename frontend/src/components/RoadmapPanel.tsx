import { Clock3 } from 'lucide-react';

interface RoadmapPanelProps {
  title: string;
  phase: string;
  description: string;
  capabilities: string[];
}

export function RoadmapPanel({ title, phase, description, capabilities }: RoadmapPanelProps) {
  return (
    <div
      className="rounded-xl border p-6"
      style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
    >
      <div className="mb-3 flex items-center gap-3">
        <span className="inline-flex items-center gap-1.5 rounded-full bg-sky-500/15 px-3 py-1 text-xs font-semibold text-sky-400">
          <Clock3 className="h-3.5 w-3.5" />
          Planned in {phase}
        </span>
      </div>
      <h2 className="text-xl font-semibold">{title}</h2>
      <p className="mt-2 max-w-2xl text-sm" style={{ color: 'var(--text-secondary)' }}>
        {description}
      </p>
      <div className="mt-5 grid gap-2 sm:grid-cols-2">
        {capabilities.map((item) => (
          <div
            key={item}
            className="rounded-lg border px-3.5 py-2.5 text-sm"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
          >
            {item}
          </div>
        ))}
      </div>
    </div>
  );
}
