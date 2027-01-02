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
            {events.length === 0 ? (
              <EmptyState title="No executions yet" description="Send a request from the Client or Explorer and its timing will appear here." />
            ) : (
              <div className="col" style={{ gap: '0.75rem' }}>
                {events.slice(0, 12).map((event, index) => (
                  <div className="activity-event" key={event.id ?? index}>
                    <span>{event.resource ?? event.action}</span>
                    <span className="muted">
                      {event.elapsed_ms != null ? `${Math.max(0, Math.round(event.elapsed_ms))} ms` : formatDate(event.created_at)}
                    </span>
                  </div>
                ))}
              </div>
            )}
            <p className="muted text-sm" style={{ marginTop: '1rem' }}>
              Latest executions from Studio history, newest first. Durations are measured by the executor.
            </p>

          </div>
        </div>
      )}
    </div>
  );
}
