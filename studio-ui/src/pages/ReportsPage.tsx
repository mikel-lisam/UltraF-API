import { useTests } from '../hooks/useTests';
import { JsonViewer } from '../components/common/JsonViewer';
import { EmptyState } from '../components/common/EmptyState';
import { LoadingState } from '../components/common/LoadingState';

export function ReportsPage() {
  const { results, loading } = useTests();
  const passed = results.filter((result) => result.passed).length;
  const failed = results.length - passed;

  return (
    <div className="page">
      <header className="page-header">
        <h1>Reports</h1>
        <p>Test summary and response details.</p>
      </header>
      {loading ? (
        <LoadingState />
      ) : results.length ? (
        <>
          <div className="stat-grid" style={{ marginBottom: '1.25rem' }}>
            <div className="stat-tile">
              <div className="stat-value">{passed}</div>
              <div className="stat-label">Passed</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value">{failed}</div>
              <div className="stat-label">Failed</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value">{results.length}</div>
              <div className="stat-label">Total</div>
            </div>
          </div>
          <div className="panel">
            <div className="panel-header"><h2>Results</h2></div>
            <div className="panel-body">
              <JsonViewer value={results} />
            </div>
          </div>
        </>
      ) : (
        <EmptyState title="No reports" description="Run tests to generate a report." />
      )}
    </div>
  );
}
