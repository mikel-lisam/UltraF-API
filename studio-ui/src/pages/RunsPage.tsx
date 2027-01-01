import { useTests } from '../hooks/useTests';
import { TestResults } from '../components/testing/TestResults';
import { EmptyState } from '../components/common/EmptyState';

export function RunsPage() {
  const { results, loading } = useTests();
  const passed = results.filter((result) => result.passed).length;
  const failed = results.length - passed;

  return (
    <div className="page">
      <header className="page-header">
        <h1>Runs & Reports</h1>
        <p>Review recent test executions and summary reports.</p>
      </header>
      {loading ? (
        <div className="loading-state">Loading runs…</div>
      ) : results.length ? (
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
              <div className="stat-value">{results.length}</div>
              <div className="stat-label">Total</div>
            </div>
          </div>
          <TestResults results={results} />
        </>
      ) : (
        <EmptyState title="No runs" description="Run a test to see results here." />
      )}
    </div>
  );
}
