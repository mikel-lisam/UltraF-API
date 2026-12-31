import type { TestRunResult } from '../../types/testing';
import { StatusBadge } from '../common/StatusBadge';

export function TestResults({ results }: { results: TestRunResult[] }) {
  if (!results.length) return <p>No test runs yet.</p>;
  return <ul className="test-results">{results.map((result, index) => <li key={`${result.name}-${index}`}><StatusBadge status={result.passed ? 'passed' : 'failed'} /><strong>{result.name}</strong>{result.error && <p role="alert">{result.error}</p>}</li>)}</ul>;
}
