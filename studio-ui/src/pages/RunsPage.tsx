import { useEffect, useState } from 'react';
import { listTestRuns } from '../features/testing/test-api';
import type { TestRunRecord } from '../features/testing/test-types';
import { StatusBadge } from '../components/common/StatusBadge';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { errorMessage } from '../utils/errors';
import { formatDate } from '../utils/format';

export function RunsPage() {
  const [runs, setRuns] = useState<TestRunRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Runs are persisted server-side when a test executes, so this page
  // reflects earlier sessions too — not just runs made since mounting.
  useEffect(() => {
    let active = true;
    listTestRuns()
      .then((records) => {
        if (active) setRuns(records);
      })
      .catch((cause) => {
        if (active) setError(errorMessage(cause));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const passed = runs.filter((run) => run.passed).length;
  const failed = runs.length - passed;

  return (
    <div className="page">
      <header className="page-header">
        <h1>Runs & Reports</h1>
        <p>Review recent test executions and summary reports.</p>
      </header>
      {error ? (
        <ErrorState error={error} />
      ) : loading ? (
        <LoadingState label="Loading runs…" />
      ) : runs.length ? (
        <>
          <div className="stat-grid" style={{ marginBottom: '1.25rem' }}>
            <div className="stat-tile">
              <div className="stat-value" style={{ color: 'var(--color-success)' }}>{passed}</div>
              <div className="stat-label">Passed</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value" style={{ color: 'var(--color-danger)' }}>{failed}</div>
              <div className="stat-label">Failed</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value">{runs.length}</div>
              <div className="stat-label">Total</div>
            </div>
          </div>
          <ul className="resource-list">
            {runs.map((run, index) => (
              <li key={run.id ?? `${run.name}-${run.created_at ?? index}`}>
                <div>
                  <StatusBadge status={run.passed ? 'passed' : 'failed'} />{' '}
                  <strong>{run.name}</strong>
                  {run.error && <p role="alert">{run.error}</p>}
                </div>
                <time className="muted text-sm">{formatDate(run.created_at)}</time>
              </li>
            ))}
          </ul>
        </>
      ) : (
        <EmptyState title="No runs" description="Run a test to see results here." />
      )}
    </div>
  );
}
