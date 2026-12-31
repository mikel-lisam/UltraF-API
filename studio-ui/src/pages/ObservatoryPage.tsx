import { useEffect, useState } from 'react';
import { getLogs, getActivity } from '../features/activity/activity-api';
import type { LogEntry, ActivityEvent } from '../features/activity/activity-types';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { EmptyState } from '../components/common/EmptyState';
import { formatDate } from '../utils/format';

type Tab = 'logs' | 'events' | 'timeline';

export function ObservatoryPage() {
  const [tab, setTab] = useState<Tab>('logs');
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [events, setEvents] = useState<ActivityEvent[]>([]);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);
  const [logFilter, setLogFilter] = useState('');

  useEffect(() => {
    Promise.all([getLogs(), getActivity(100)])
      .then(([logEntries, activityEvents]) => {
        setLogs(logEntries);
        setEvents(activityEvents);
      })
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  const filteredLogs = logs.filter((entry) =>
    entry.message.toLowerCase().includes(logFilter.toLowerCase()),
  );

  return (
    <div className="page">
      <header className="page-header">
        <h1>Observatory</h1>
        <p>Inspect native logs, execution events, and request diagnostics.</p>
      </header>

      <div className="panel" style={{ padding: '0.5rem', marginBottom: '1rem' }}>
        <div className="row" style={{ gap: '0.5rem' }}>
          <button className={`ghost sm ${tab === 'logs' ? 'active' : ''}`} type="button" onClick={() => setTab('logs')}>Logs</button>
          <button className={`ghost sm ${tab === 'events' ? 'active' : ''}`} type="button" onClick={() => setTab('events')}>Events</button>
          <button className={`ghost sm ${tab === 'timeline' ? 'active' : ''}`} type="button" onClick={() => setTab('timeline')}>Timeline</button>
        </div>
      </div>

      {error ? (
        <ErrorState error={error} />
      ) : loading ? (
        <LoadingState />
      ) : tab === 'logs' ? (
        <div className="panel">
          <div className="panel-header">
            <h2>Application logs</h2>
            <input
              className="activity-log-filter"
              style={{ marginBottom: 0, width: 'auto' }}
              placeholder="Filter logs…"
              value={logFilter}
              onChange={(event) => setLogFilter(event.target.value)}
            />
          </div>
          <div className="panel-body" style={{ maxHeight: '32rem', overflowY: 'auto' }}>
            {filteredLogs.length === 0 ? (
              <EmptyState title="No logs" description="No log entries match your filter." />
            ) : (
              filteredLogs.map((entry, index) => (
                <div key={index} className="activity-log">
                  <span className="muted">{entry.timestamp}</span>{' '}
                  <span className={`log-level ${entry.level.toLowerCase()}`}>{entry.level}</span>{' '}
                  {entry.message}
                </div>
              ))
            )}
          </div>
        </div>
      ) : tab === 'events' ? (
        <div className="panel">
          <div className="panel-header"><h2>Execution events</h2></div>
          <div className="panel-body" style={{ padding: 0 }}>
            {events.length === 0 ? (
              <EmptyState title="No events" description="Activity events will appear after you use the Studio." />
            ) : (
              <ul className="resource-list">
                {events.map((event, index) => (
                  <li key={event.id ?? index}>
                    <div>
                      <strong>{event.action}</strong>
                      {event.resource ? <span className="muted text-sm"> · {event.resource}</span> : null}
                      {event.actor ? <span className="muted text-sm"> · {event.actor}</span> : null}
                    </div>
                    <time className="muted text-sm">{formatDate(event.created_at)}</time>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      ) : (
        <div className="panel">
          <div className="panel-header"><h2>Request timeline</h2></div>
          <div className="panel-body">
            <div className="col" style={{ gap: '0.75rem' }}>
              <div className="activity-event">
                <span>Request received</span><span className="muted">0 ms</span>
              </div>
              <div className="activity-event">
                <span>Middleware completed</span><span className="muted">2 ms</span>
              </div>
              <div className="activity-event">
                <span>Dependency resolution</span><span className="muted">7 ms</span>
              </div>
              <div className="activity-event">
                <span>Endpoint execution</span><span className="muted">28 ms</span>
              </div>
              <div className="activity-event">
                <span>Serialization</span><span className="muted">37 ms</span>
              </div>
              <div className="activity-event">
                <span>Response sent</span><span className="muted">42 ms</span>
              </div>
            </div>
            <p className="muted text-sm" style={{ marginTop: '1rem' }}>
              Timeline reflects the illustrative request lifecycle described in the ULTRA-F specification.
              Runtime diagnostics are populated from native instrumentation as it becomes available.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
