import { useEffect, useState } from 'react';
import { getLogs } from '../features/activity/activity-api';
import type { LogEntry } from '../features/activity/activity-types';
import { CodeEditor } from '../components/common/CodeEditor';
import { ErrorState } from '../components/common/ErrorState';

export function LogsPage() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [error, setError] = useState<unknown>(null);
  useEffect(() => { getLogs().then(setLogs).catch(setError); }, []);
  return <div className="page"><header className="page-header"><h1>Logs</h1><p>Recent application log entries.</p></header>{error ? <ErrorState error={error} /> : <CodeEditor label="Application logs" readOnly value={logs.map((entry) => `${entry.timestamp} ${entry.level} ${entry.message}`).join('\n')} onChange={() => undefined} rows={20} />}</div>;
}
