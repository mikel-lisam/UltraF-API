import { useTests } from '../hooks/useTests';
import { TestResults } from '../components/testing/TestResults';
import { EmptyState } from '../components/common/EmptyState';

export function RunsPage() {
  const { results } = useTests();
  return <div className="page"><header className="page-header"><h1>Test runs</h1><p>Review recent test executions.</p></header>{results.length ? <TestResults results={results} /> : <EmptyState title="No runs" description="Run a test to see results here." />}</div>;
}
