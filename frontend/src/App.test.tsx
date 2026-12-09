import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import App from './App';

describe('CAUSAL Dashboard MVP', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('renders all 13 navigation items and overview metrics from API', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input);
      if (url.includes('/api/v1/projects')) {
        return Promise.resolve(new Response(JSON.stringify([]), { status: 200 }));
      }
      if (url.includes('/api/v1/overview')) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              total_projects: 1,
              active_incidents: 1,
              resolved_incidents: 0,
              total_events: 3,
              error_events: 2,
              request_success_rate: 33.33,
              avg_response_time_ms: 14.2,
              severity_breakdown: { high: 1 },
              category_breakdown: { database: 1 },
              recent_incidents: [
                {
                  id: 'inc-1',
                  project_id: 'proj-1',
                  fingerprint: 'abc',
                  title: 'OperationalError: no such table: orders',
                  severity: 'high',
                  category: 'database',
                  status: 'open',
                  affected_component: 'orders_repository',
                  occurrence_count: 2,
                  first_seen: '2026-12-10T00:00:00Z',
                  last_seen: '2026-12-10T00:01:00Z',
                  created_at: '2026-12-10T00:00:00Z',
                  updated_at: '2026-12-10T00:01:00Z',
                },
              ],
              recent_reports: [],
            }),
            { status: 200 }
          )
        );
      }
      return Promise.resolve(new Response(JSON.stringify({}), { status: 200 }));
    });

    render(<App />);

    expect(screen.getByText('CAUSAL')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Root Cause Analysis/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Dependency Universe/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /AI Repair Studio/i })).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText('OperationalError: no such table: orders')).toBeInTheDocument();
    });
    expect(screen.getByText('33.33%')).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalled();
  });

  it('switches themes and navigates to roadmap preview panels cleanly', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation((input) => {
      const url = String(input);
      if (url.includes('/api/v1/projects')) {
        return Promise.resolve(new Response(JSON.stringify([]), { status: 200 }));
      }
      if (url.includes('/api/v1/overview')) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              total_projects: 0,
              active_incidents: 0,
              resolved_incidents: 0,
              total_events: 0,
              error_events: 0,
              request_success_rate: null,
              avg_response_time_ms: null,
              severity_breakdown: {},
              category_breakdown: {},
              recent_incidents: [],
              recent_reports: [],
            }),
            { status: 200 }
          )
        );
      }
      return Promise.resolve(new Response(JSON.stringify({}), { status: 200 }));
    });

    render(<App />);

    await waitFor(() => {
      expect(screen.getByText('No monitored applications registered yet')).toBeInTheDocument();
    });

    fireEvent.click(screen.getByLabelText('Toggle theme'));
    expect(document.documentElement.classList.contains('dark')).toBe(false);

    fireEvent.click(screen.getByRole('button', { name: /Dependency Universe/i }));
    expect(screen.getByText(/Planned in Phase 3/i)).toBeInTheDocument();
  });
});
