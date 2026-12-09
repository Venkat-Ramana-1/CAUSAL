import type { IncidentStatus, Severity } from '../types/causal';

const SEVERITY_STYLES: Record<Severity, string> = {
  critical: 'bg-rose-500/15 text-rose-500 border-rose-500/30',
  high: 'bg-orange-500/15 text-orange-500 border-orange-500/30',
  medium: 'bg-amber-500/15 text-amber-500 border-amber-500/30',
  low: 'bg-sky-500/15 text-sky-500 border-sky-500/30',
};

const STATUS_STYLES: Record<IncidentStatus, string> = {
  open: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
  investigating: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  repaired: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  resolved: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
};

export function SeverityBadge({ severity }: { severity: Severity }) {
  const cls = SEVERITY_STYLES[severity] ?? SEVERITY_STYLES.medium;
  return (
    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium uppercase tracking-wide ${cls}`}>
      {severity}
    </span>
  );
}

export function StatusBadge({ status }: { status: IncidentStatus }) {
  const cls = STATUS_STYLES[status] ?? STATUS_STYLES.open;
  return (
    <span className={`inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium capitalize ${cls}`}>
      {status}
    </span>
  );
}
