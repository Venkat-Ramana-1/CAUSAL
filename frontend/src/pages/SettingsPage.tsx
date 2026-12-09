import { useEffect, useState } from 'react';
import { causalApi } from '../services/api';
import type { HealthInfo } from '../types/causal';

interface SettingsPageProps {
  theme: 'dark' | 'light';
  onToggleTheme: () => void;
}

export function SettingsPage({ theme, onToggleTheme }: SettingsPageProps) {
  const [health, setHealth] = useState<HealthInfo | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    causalApi
      .getHealth()
      .then(setHealth)
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <div className="space-y-6">
      <div
        className="rounded-xl border p-5"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        <h3 className="text-base font-semibold">Appearance & Workspace Preferences</h3>
        <div className="mt-4 flex items-center justify-between">
          <div>
            <div className="text-sm font-medium">Dashboard Theme</div>
            <div className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Switch between dark and light high-contrast themes.
            </div>
          </div>
          <button
            type="button"
            onClick={onToggleTheme}
            className="rounded-lg border px-3.5 py-1.5 text-sm font-medium"
            style={{ borderColor: 'var(--border-subtle)' }}
          >
            Current: {theme === 'dark' ? 'Dark' : 'Light'}
          </button>
        </div>
      </div>

      <div
        className="rounded-xl border p-5"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        <h3 className="text-base font-semibold">Backend Health & AI Provider Mode</h3>
        {error ? (
          <p className="mt-2 text-sm text-rose-400">Unable to reach backend: {error}</p>
        ) : !health ? (
          <p className="mt-2 text-sm" style={{ color: 'var(--text-secondary)' }}>Checking backend status...</p>
        ) : (
          <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-xs" style={{ color: 'var(--text-secondary)' }}>Database Status</dt>
              <dd className="font-medium text-emerald-400">{health.database_ok ? 'SQLite WAL Connected' : 'Disconnected'}</dd>
            </div>
            <div>
              <dt className="text-xs" style={{ color: 'var(--text-secondary)' }}>Active AI Provider</dt>
              <dd className="font-mono font-medium">{health.ai_provider} (Ollama & Cloud added in Phase 2)</dd>
            </div>
            <div>
              <dt className="text-xs" style={{ color: 'var(--text-secondary)' }}>Stored Entities</dt>
              <dd>{health.projects_count} projects • {health.incidents_count} incidents • {health.events_count} events</dd>
            </div>
            <div>
              <dt className="text-xs" style={{ color: 'var(--text-secondary)' }}>Privacy Policy</dt>
              <dd>Local-first storage; secret redaction enabled before DB writes</dd>
            </div>
          </dl>
        )}
      </div>
    </div>
  );
}
