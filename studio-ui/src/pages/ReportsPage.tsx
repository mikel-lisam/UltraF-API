import { useTests } from '../hooks/useTests';
import { JsonViewer } from '../components/common/JsonViewer';
import { EmptyState } from '../components/common/EmptyState';

export function ReportsPage() {
  const { results } = useTests();
  const passed = results.filter((result) => result.passed).length;
  return <div className="page"><header className="page-header"><h1>Reports</h1><p>Test summary and response details.</p></header>{results.length ? <><p>{passed} of {results.length} tests passed</p><JsonViewer value={results} /></> : <EmptyState title="No reports" description="Run tests to generate a report." />}</div>;
}
