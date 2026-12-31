import { useEffect } from 'react';
import { useActivity } from '../../features/activity/activity-context';
import { formatDate } from '../../utils/format';

export function ActivityPanel({ onClose }: { onClose: () => void }) {
  const { events, logs, logFilter, setLogFilter, refresh } = useActivity();

  useEffect(() => {
    refresh();
    const interval = window.setInterval(refresh, 5000);
    return () => window.clearInterval(interval);
  }, [refresh]);

  const filteredLogs = logs.filter((entry) =>
    entry.message.toLowerCase().includes(logFilter.toLowerCase()),
  );

  return (
    <div className="activity-panel" role="complementary" aria-label="Activity">
      <div className="activity-panel-header">
        <h2>Activity</h2>
        <button className="ghost sm" type="button" onClick={onClose} aria-label="Close activity panel">✕</button>
      </div>
      <div className="activity-panel-body">
        <div className="activity-panel-section">
          <h3>Recent events</h3>
          {events.length === 0 ? (
            <p className="muted text-sm">No recent activity.</p>
          ) : (
            events.slice(0, 20).map((event, index) => (
              <div key={event.id ?? index} className="activity-event">
                <span>
                  <strong>{event.action}</strong>
                  {event.resource ? <span className="muted"> · {event.resource}</span> : null}
                </span>
                <span className="muted text-sm">{formatDate(event.created_at)}</span>
              </div>
            ))
          )}
        </div>
        <div className="activity-panel-section">
          <h3>Server logs</h3>
          <input
            className="activity-log-filter"
            placeholder="Filter logs…"
            value={logFilter}
            onChange={(event) => setLogFilter(event.target.value)}
            aria-label="Filter logs"
          />
          {filteredLogs.length === 0 ? (
            <p className="muted text-sm">No log entries.</p>
          ) : (
            filteredLogs.slice(0, 50).map((entry, index) => (
              <div key={index} className="activity-log">
                <span className="muted">{entry.timestamp}</span>{' '}
                <span className={`log-level ${entry.level.toLowerCase()}`}>{entry.level}</span>{' '}
                {entry.message}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
