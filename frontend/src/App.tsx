import { useEffect, useState } from 'react';
import {
  Activity,
  AlertOctagon,
  Boxes,
  BrainCircuit,
  FileBarChart2,
  FlaskConical,
  FolderGit2,
  FolderKanban,
  GitBranch,
  History,
  LayoutDashboard,
  Menu,
  Moon,
  Puzzle,
  Settings,
  Sun,
  Wrench,
  X,
} from 'lucide-react';
import { causalApi } from './services/api';
import type { LiveStreamMessage, Project } from './types/causal';
import { OverviewPage } from './pages/OverviewPage';
import { ProjectsPage } from './pages/ProjectsPage';
import { LiveMonitorPage } from './pages/LiveMonitorPage';
import { ErrorExplorerPage } from './pages/ErrorExplorerPage';
import { RootCausePage } from './pages/RootCausePage';
import { SettingsPage } from './pages/SettingsPage';
import { RoadmapPanel } from './components/RoadmapPanel';

type NavId =
  | 'overview'
  | 'projects'
  | 'live'
  | 'errors'
  | 'rca'
  | 'timeline'
  | 'universe'
  | 'repair'
  | 'lab'
  | 'github'
  | 'reports'
  | 'extensions'
  | 'settings';

interface NavItem {
  id: NavId;
  label: string;
  icon: typeof LayoutDashboard;
  phaseBadge?: string;
}

const NAV_ITEMS: NavItem[] = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'projects', label: 'Projects', icon: FolderKanban },
  { id: 'live', label: 'Live Monitor', icon: Activity },
  { id: 'errors', label: 'Error Explorer', icon: AlertOctagon },
  { id: 'rca', label: 'Root Cause Analysis', icon: BrainCircuit },
  { id: 'timeline', label: 'Execution Timeline', icon: History, phaseBadge: 'P3' },
  { id: 'universe', label: 'Dependency Universe', icon: Boxes, phaseBadge: 'P3' },
  { id: 'repair', label: 'AI Repair Studio', icon: Wrench, phaseBadge: 'P4' },
  { id: 'lab', label: 'Testing Laboratory', icon: FlaskConical, phaseBadge: 'P3' },
  { id: 'github', label: 'GitHub Integration', icon: FolderGit2, phaseBadge: 'P5' },
  { id: 'reports', label: 'Reports', icon: FileBarChart2, phaseBadge: 'P5' },
  { id: 'extensions', label: 'Extensions', icon: Puzzle, phaseBadge: 'P5' },
  { id: 'settings', label: 'Settings', icon: Settings },
];

function readStoredTheme(): 'dark' | 'light' {
  try {
    const storage = typeof window !== 'undefined' ? window.localStorage : undefined;
    if (storage && typeof storage.getItem === 'function') {
      return storage.getItem('causal_theme') === 'light' ? 'light' : 'dark';
    }
  } catch {
    // ignore storage restriction
  }
  return 'dark';
}

function writeStoredTheme(theme: 'dark' | 'light'): void {
  try {
    const storage = typeof window !== 'undefined' ? window.localStorage : undefined;
    if (storage && typeof storage.setItem === 'function') {
      storage.setItem('causal_theme', theme);
    }
  } catch {
    // ignore storage restriction
  }
}

export function App() {
  const [activeNav, setActiveNav] = useState<NavId>('overview');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [theme, setTheme] = useState<'dark' | 'light'>(readStoredTheme);
  const [projects, setProjects] = useState<Project[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState('');
  const [focusedIncidentId, setFocusedIncidentId] = useState<string | null>(null);
  const [wsStatus, setWsStatus] = useState<'connected' | 'connecting' | 'disconnected'>('connecting');
  const [streamEvents, setStreamEvents] = useState<LiveStreamMessage[]>([]);

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    writeStoredTheme(theme);
  }, [theme]);

  const refreshProjects = () => {
    causalApi
      .listProjects()
      .then(setProjects)
      .catch(() => {
        // pages handle connection errors explicitly
      });
  };

  useEffect(() => {
    refreshProjects();
  }, []);

  useEffect(() => {
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${proto}//${window.location.host}/ws/live`;
    let socket: WebSocket | null = null;
    let alive = true;

    try {
      socket = new WebSocket(wsUrl);
      setWsStatus('connecting');
      socket.onopen = () => {
        if (alive) setWsStatus('connected');
      };
      socket.onmessage = (evt) => {
        if (!alive) return;
        try {
          const parsed = JSON.parse(evt.data) as LiveStreamMessage;
          setStreamEvents((prev) => [parsed, ...prev].slice(0, 100));
        } catch {
          // ignore malformed messages
        }
      };
      socket.onclose = () => {
        if (alive) setWsStatus('disconnected');
      };
      socket.onerror = () => {
        if (alive) setWsStatus('disconnected');
      };
    } catch {
      setWsStatus('disconnected');
    }

    return () => {
      alive = false;
      socket?.close();
    };
  }, []);

  const handleInspectIncident = (incidentId: string) => {
    setFocusedIncidentId(incidentId);
    setActiveNav('rca');
  };

  const renderMainContent = () => {
    switch (activeNav) {
      case 'overview':
        return (
          <OverviewPage
            selectedProjectId={selectedProjectId}
            onInspectIncident={handleInspectIncident}
            onNavigateProjects={() => setActiveNav('projects')}
          />
        );
      case 'projects':
        return <ProjectsPage onProjectsChanged={refreshProjects} />;
      case 'live':
        return (
          <LiveMonitorPage
            wsStatus={wsStatus}
            streamEvents={streamEvents}
            onClear={() => setStreamEvents([])}
          />
        );
      case 'errors':
        return <ErrorExplorerPage selectedProjectId={selectedProjectId} />;
      case 'rca':
        return (
          <RootCausePage
            selectedProjectId={selectedProjectId}
            initialIncidentId={focusedIncidentId}
          />
        );
      case 'settings':
        return (
          <SettingsPage
            theme={theme}
            onToggleTheme={() => setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))}
          />
        );
      case 'timeline':
        return (
          <RoadmapPanel
            title="Execution Timeline (Trace-Based Replay)"
            phase="Phase 3"
            description="Interactive span playback reconstructing request initiation, function calls, DB queries, latencies, and sanitized snapshots."
            capabilities={[
              'Play / Pause / Next / Previous event stepping',
              'Timeline scrubber & playback speed controls',
              'Span duration waterfall & exception markers',
              'Honest trace-based replay (no fabricated memory claims)',
            ]}
          />
        );
      case 'universe':
        return (
          <RoadmapPanel
            title="Dependency Universe (2D & 3D Architecture Graph)"
            phase="Phase 3"
            description="Interactive architecture graph visualizing Python AST modules, functions, APIs, databases, and evidence-backed failure propagation."
            capabilities={[
              'Lightweight 2D mode via React Flow',
              'Lazy-loaded 3D Three.js architecture universe',
              'Failure propagation path highlighting',
              'Node search, filtering & 16 GB RAM node limits',
            ]}
          />
        );
      case 'repair':
        return (
          <RoadmapPanel
            title="AI Repair Studio"
            phase="Phase 4"
            description="IDE-style repair workbench with Monaco side-by-side diffs, human approval gates, isolated test verification, and one-click rollback."
            capabilities={[
              'Side-by-side Monaco diff viewer & .patch export',
              'Explicit human approval gate before file edits',
              'Isolated verification runner (syntax, startup, pytest)',
              'Git repair branch creation & rollback',
            ]}
          />
        );
      case 'lab':
        return (
          <RoadmapPanel
            title="Failure Simulation Laboratory"
            phase="Phase 3"
            description="Controlled fault injection workspace for authorized local demo applications (DB down, API timeouts, bad config, latency)."
            capabilities={[
              'Database unavailable & schema mismatch scenarios',
              'Downstream timeout & mock service failure injection',
              'Latency spike simulation',
              'Strict localhost isolation from production hosts',
            ]}
          />
        );
      case 'github':
        return (
          <RoadmapPanel
            title="GitHub Integration"
            phase="Phase 5"
            description="Optional minimum-scope GitHub integration correlating recent commits and failed CI runs with runtime incidents."
            capabilities={[
              'Inspect authorized repo structure & commits',
              'Correlate incident onset with recent code diffs',
              'Draft Markdown issues & suggested PRs',
              'Explicit confirmation before any remote push/PR',
            ]}
          />
        );
      case 'reports':
        return (
          <RoadmapPanel
            title="Incident & Verification Reports"
            phase="Phase 5"
            description="Export structured Markdown, JSON, and HTML incident reports linking root cause evidence, propagation paths, and test results."
            capabilities={[
              'Complete Markdown & JSON incident export',
              'Before/after test verification audit trail',
              'Shareable postmortem templates',
              'Secret-redacted evidence snapshots',
            ]}
          />
        );
      case 'extensions':
        return (
          <RoadmapPanel
            title="Extensions & SDK Ecosystem"
            phase="Phase 5"
            description="Plugin hooks, publishable Python SDK (FastAPI/Flask), Node.js SDK, and VS Code extension integration."
            capabilities={[
              'causal-sdk Python package with FastAPI & Flask hooks',
              'Node.js / TypeScript telemetry SDK',
              'VS Code incident & RCA sidebar extension',
              'Custom analyzer & exporter plugin registry',
            ]}
          />
        );
    }
  };

  const currentNav = NAV_ITEMS.find((n) => n.id === activeNav)!;

  return (
    <div className="flex min-h-screen">
      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-30 flex w-64 flex-col border-r transition-transform lg:static lg:translate-x-0 ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
        style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
      >
        <div className="flex items-center justify-between border-b px-4 py-4" style={{ borderColor: 'var(--border-subtle)' }}>
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-600 text-white">
              <GitBranch className="h-4 w-4" />
            </div>
            <div>
              <div className="text-sm font-bold tracking-wide">CAUSAL</div>
              <div className="text-[11px]" style={{ color: 'var(--text-secondary)' }}>
                Failure Intelligence
              </div>
            </div>
          </div>
          <button type="button" onClick={() => setMobileOpen(false)} className="lg:hidden">
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto p-3" aria-label="Main Navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = activeNav === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  setActiveNav(item.id);
                  setMobileOpen(false);
                }}
                className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm transition ${
                  active ? 'bg-sky-600/15 font-semibold text-sky-400' : 'hover:bg-slate-500/10'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </span>
                {item.phaseBadge && (
                  <span
                    className="rounded px-1.5 py-0.5 text-[10px] font-semibold"
                    style={{ backgroundColor: 'var(--bg-elevated)', color: 'var(--text-secondary)' }}
                  >
                    {item.phaseBadge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <div className="border-t p-3 text-xs" style={{ borderColor: 'var(--border-subtle)', color: 'var(--text-secondary)' }}>
          Phase 1 MVP • Local-First Mode
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header
          className="flex flex-wrap items-center justify-between gap-3 border-b px-6 py-3.5"
          style={{ backgroundColor: 'var(--bg-surface)', borderColor: 'var(--border-subtle)' }}
        >
          <div className="flex items-center gap-3">
            <button type="button" onClick={() => setMobileOpen(true)} className="lg:hidden">
              <Menu className="h-5 w-5" />
            </button>
            <h1 className="text-lg font-semibold">{currentNav.label}</h1>
          </div>

          <div className="flex items-center gap-3">
            <select
              aria-label="Filter by project"
              value={selectedProjectId}
              onChange={(e) => setSelectedProjectId(e.target.value)}
              className="rounded-lg border px-3 py-1.5 text-xs"
              style={{ backgroundColor: 'var(--bg-elevated)', borderColor: 'var(--border-subtle)' }}
            >
              <option value="">All Projects</option>
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>

            <span
              className="hidden items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs sm:inline-flex"
              style={{ borderColor: 'var(--border-subtle)' }}
            >
              <span
                className={`h-2 w-2 rounded-full ${
                  wsStatus === 'connected' ? 'bg-emerald-400' : 'bg-amber-400'
                }`}
              />
              Live: {wsStatus}
            </span>

            <button
              type="button"
              aria-label="Toggle theme"
              onClick={() => setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'))}
              className="rounded-lg border p-2 hover:border-sky-500"
              style={{ borderColor: 'var(--border-subtle)' }}
            >
              {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
          </div>
        </header>

        <main className="flex-1 p-6">{renderMainContent()}</main>
      </div>
    </div>
  );
}

export default App;
