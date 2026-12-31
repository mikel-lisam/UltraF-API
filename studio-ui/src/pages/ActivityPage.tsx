import { useEffect, useState } from 'react';
import { getHistory } from '../features/history/history-api';
import type { HistoryEntry } from '../features/history/history-types';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { formatDate } from '../utils/format';

export function ActivityPage() {
  const [events, setEvents] = useState<HistoryEntry[]>([]);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getHistory()
      .then(setEvents)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <header className="page-header">
        <h1>Activity</h1>
        <p>Studio execution and administration events.</p>
      </header>
      {error ? <ErrorState error={error} /> : loading ? <LoadingState /> : events.length ? (
        <div className="panel">
          <div className="panel-body" style={{ padding: 0 }}>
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
          </div>
        </div>
      ) : <EmptyState title="No activity" description="Activity will appear after you use Studio." />}
    </div>
  );
}
