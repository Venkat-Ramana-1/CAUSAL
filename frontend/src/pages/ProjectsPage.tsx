import { useEffect, useState } from 'react';
import { Copy, KeyRound, Plus, RefreshCw, Trash2 } from 'lucide-react';
import { causalApi } from '../services/api';
import type { Project, ProjectCreated } from '../types/causal';

interface ProjectsPageProps {
  onProjectsChanged: () => void;
}

export function ProjectsPage({ onProjectsChanged }: ProjectsPageProps) {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [workspacePath, setWorkspacePath] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [revealedKey, setRevealedKey] = useState<ProjectCreated | null>(null);
  const [copied, setCopied] = useState(false);

  const loadProjects = () => {
    setLoading(true);
    causalApi
      .listProjects()
      .then((res) => {
        setProjects(res);
        setError(null);
      })
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadProjects();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const created = await causalApi.createProject({
        name: name.trim(),
        description: description.trim(),
        workspace_path: workspacePath.trim() || undefined,
      });
      setRevealedKey(created);
      setName('');
      setDescription('');
      setWorkspacePath('');
      loadProjects();
      onProjectsChanged();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleRotate = async (id: string) => {
    try {
      const rotated = await causalApi.rotateProjectKey(id);
      setRevealedKey(rotated);
      loadProjects();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const handleDelete = async (project: Project) => {
    try {
      await causalApi.deleteProject(project.id);
      if (revealedKey?.id === project.id) setRevealedKey(null);
      loadProjects();
      onProjectsChanged();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const copyKey = async (value: string) => {
    try {
      await navigator.clipboard.writeText(value);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  return (
    <div className="space-y-6">
      {revealedKey && (
        <div className="rounded-xl border border-emerald-500/40 bg-emerald-500/10 p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h4 className="text-sm font-semibold text-emerald-400">
                Scoped Ingestion Key for {revealedKey.name} (shown once)
              </h4>
              <p className="mt-1 font-mono text-xs">{revealedKey.api_key}</p>
            </div>
            <button
              type="button"
              onClick={() => copyKey(revealedKey.api_key)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-emerald-500/40 px-3 py-1.5 text-xs font-medium text-emerald-300 hover:bg-emerald-500/15"
            >
              <Copy className="h-3.5 w-3.5" />
              {copied ? 'Copied' : 'Copy Key'}
            </button>
          </div>
        </div>
      )}

      {error && (
        <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-400">
          {error}
        </div>
      )}

      <form
        onSubmit={handleCreate}
        className="rounded-xl border p-5"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        <h3 className="text-base font-semibold">Register Monitored Application</h3>
        <div className="mt-4 grid gap-4 md:grid-cols-3">
          <input
            type="text"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Project name (e.g. Demo Orders Service)"
            className="rounded-lg border px-3 py-2 text-sm outline-none focus:border-sky-500"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
          />
          <input
            type="text"
            value={workspacePath}
            onChange={(e) => setWorkspacePath(e.target.value)}
            placeholder="Optional local workspace path"
            className="rounded-lg border px-3 py-2 text-sm outline-none focus:border-sky-500"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
          />
          <input
            type="text"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Short description"
            className="rounded-lg border px-3 py-2 text-sm outline-none focus:border-sky-500"
            style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
          />
        </div>
        <button
          type="submit"
          disabled={submitting}
          className="mt-4 inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white hover:bg-sky-500 disabled:opacity-50"
        >
          <Plus className="h-4 w-4" />
          {submitting ? 'Registering...' : 'Register Project'}
        </button>
      </form>

      <div
        className="rounded-xl border p-5"
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        <h3 className="mb-4 text-base font-semibold">Registered Projects</h3>
        {loading ? (
          <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>Loading projects...</p>
        ) : projects.length === 0 ? (
          <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>No projects registered yet.</p>
        ) : (
          <div className="space-y-3">
            {projects.map((p) => (
              <div
                key={p.id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-lg border p-4"
                style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-semibold">{p.name}</span>
                    <span className="rounded bg-sky-500/15 px-2 py-0.5 font-mono text-xs text-sky-400">
                      {p.api_key_prefix}...
                    </span>
                  </div>
                  <p className="mt-1 text-xs" style={{ color: 'var(--text-secondary)' }}>
                    {p.description || 'No description'} • Workspace: {p.workspace_path || 'Not bound'}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleRotate(p.id)}
                    className="inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium hover:border-sky-500"
                    style={{ borderColor: 'var(--border-subtle)' }}
                  >
                    <KeyRound className="h-3.5 w-3.5" />
                    Rotate Key
                  </button>
                  <button
                    type="button"
                    onClick={() => causalApi.purgeProjectEvents(p.id).then(onProjectsChanged)}
                    className="inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium hover:border-amber-500"
                    style={{ borderColor: 'var(--border-subtle)' }}
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Purge Events
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(p)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-rose-500/30 px-3 py-1.5 text-xs font-medium text-rose-400 hover:bg-rose-500/10"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                    Delete
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
