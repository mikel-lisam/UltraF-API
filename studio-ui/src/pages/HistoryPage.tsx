import { useEffect, useState } from 'react';
import { getHistory } from '../features/history/history-api';
import type { HistoryEntry } from '../features/history/history-types';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { EmptyState } from '../components/common/EmptyState';
import { formatDate } from '../utils/format';

export function HistoryPage() {
  const [entries, setEntries] = useState<HistoryEntry[]>([]);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getHistory()
      .then(setEntries)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <header className="page-header">
        <h1>History</h1>
        <p>A chronological record of Studio executions and actions.</p>
      </header>
      {error ? <ErrorState error={error} /> : loading ? <LoadingState /> : entries.length ? (
        <div className="panel">
          <div className="panel-body" style={{ padding: 0 }}>
            <ul className="resource-list">
              {entries.map((entry, index) => (
                <li key={entry.id ?? index}>
                  <div>
                    <strong>{entry.action}</strong>
                    {entry.resource ? <span className="muted text-sm"> · {entry.resource}</span> : null}
                    {entry.actor ? <span className="muted text-sm"> · {entry.actor}</span> : null}
                  </div>
                  <time className="muted text-sm">{formatDate(entry.created_at)}</time>
                </li>
              ))}
            </ul>
          </div>
        </div>
      ) : <EmptyState title="No history" description="Studio activity will appear here once you start using the workspace." />}
    </div>
  );
}
