import type { TestRunResult } from '../../types/testing';

export function TestRunner({ onRun, running = false, results = [] }: { onRun: () => void; running?: boolean; results?: TestRunResult[] }) {
  return <div className="test-runner"><button type="button" className="primary" disabled={running} onClick={onRun}>{running ? 'Running…' : 'Run tests'}</button>{results.length > 0 && <span>{results.filter((result) => result.passed).length}/{results.length} passed</span>}</div>;
}
