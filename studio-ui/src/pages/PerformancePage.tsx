import { useState } from 'react';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';
import { LoadingState } from '../components/common/LoadingState';
import { StatusBadge } from '../components/common/StatusBadge';
import { formatDuration } from '../utils/format';
import { runPerformanceTest, type PerformanceRunResult } from '../features/performance/performance-api';

export function PerformancePage() {
  const [method, setMethod] = useState('GET');
  const [url, setUrl] = useState('/api/hello');
  const [users, setUsers] = useState(10);
  const [duration, setDuration] = useState(5);
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<PerformanceRunResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const run = async () => {
    setRunning(true);
    setError(null);
    setResult(null);
    try {
      const response = await runPerformanceTest({
        request: { method, url },
        virtual_users: users,
        duration,
      });
      setResult(response);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Performance test failed');
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Performance Lab</h1>
        <p>Run load tests and inspect latency, throughput, and error-rate metrics.</p>
      </header>

      <div className="panel" style={{ padding: '1.25rem', marginBottom: '1.25rem' }}>
        <div className="inline-form">
          <select value={method} onChange={(event) => setMethod(event.target.value)} style={{ width: 'auto' }}>
            {['GET', 'POST', 'PUT', 'PATCH', 'DELETE'].map((m) => (
              <option key={m}>{m}</option>
            ))}
          </select>
          <input value={url} onChange={(event) => setUrl(event.target.value)} placeholder="Target path" style={{ flex: 1, minWidth: '12rem' }} />
          <label className="row text-sm muted" style={{ gap: '0.4rem' }}>
            Virtual users
            <input type="number" value={users} onChange={(event) => setUsers(Number(event.target.value))} style={{ width: '5rem' }} min={1} max={500} />
          </label>
          <label className="row text-sm muted" style={{ gap: '0.4rem' }}>
            Duration (s)
            <input type="number" value={duration} onChange={(event) => setDuration(Number(event.target.value))} style={{ width: '5rem' }} min={0.1} max={600} />
          </label>
          <button className="primary" type="button" onClick={run} disabled={running}>
            {running ? 'Running…' : 'Run test'}
          </button>
        </div>
      </div>

      {error && <ErrorState error={error} />}
      {running && <LoadingState label="Running load test…" />}

      {result && !running && (
        <>
          <div className="stat-grid" style={{ marginBottom: '1.25rem' }}>
            <div className="stat-tile">
              <div className="stat-value">{result.total}</div>
              <div className="stat-label">Requests</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value">{result.throughput}<span className="muted text-sm" style={{ fontSize: '1rem' }}> rps</span></div>
              <div className="stat-label">Throughput</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value">{formatDuration(result.avg_ms)}</div>
              <div className="stat-label">Avg latency</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value">{formatDuration(result.p95)}</div>
              <div className="stat-label">p95 latency</div>
            </div>
            <div className="stat-tile">
              <div className="stat-value">{formatDuration(result.p99)}</div>
              <div className="stat-label">p99 latency</div>
            </div>
          </div>
          <div className="panel">
            <div className="panel-header"><h2>Results</h2></div>
            <div className="panel-body">
              <div className="row-wrap" style={{ justifyContent: 'space-between' }}>
                <span className="row"><StatusBadge status={result.passed} /> {result.passed} passed</span>
                <span className="row"><StatusBadge status="failed" /> {result.failed} failed</span>
                <span className="row"><StatusBadge status={result.error_rate > 1 ? 'warning' : 'success'} /> {result.error_rate}% error rate</span>
              </div>
              <hr className="divider" />
              <dl>
                <div><dt>p50 latency</dt><dd className="text-mono">{formatDuration(result.p50)}</dd></div>
                <div><dt>p95 latency</dt><dd className="text-mono">{formatDuration(result.p95)}</dd></div>
                <div><dt>p99 latency</dt><dd className="text-mono">{formatDuration(result.p99)}</dd></div>
                <div><dt>Min / Max</dt><dd className="text-mono">{formatDuration(result.min_ms)} / {formatDuration(result.max_ms)}</dd></div>
                <div><dt>Duration</dt><dd className="text-mono">{formatDuration(result.duration_ms)}</dd></div>
                <div><dt>Target</dt><dd className="text-mono">{result.method} {result.url}</dd></div>
              </dl>
            </div>
          </div>
        </>
      )}
      {!result && !running && !error && (
        <EmptyState title="No performance runs" description="Configure a target and run a load test to see metrics." />
      )}
    </div>
  );
}
