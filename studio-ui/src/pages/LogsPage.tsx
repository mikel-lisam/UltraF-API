import { useEffect, useState } from 'react';
import { getLogs, exportLogs } from '../features/activity/activity-api';
import type { LogEntry } from '../features/activity/activity-types';
import { CodeEditor } from '../components/common/CodeEditor';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';

export function LogsPage() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState<'json' | 'txt' | null>(null);

  useEffect(() => {
    getLogs()
      .then(setLogs)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  const handleExport = async (format: 'json' | 'txt') => {
    setExporting(format);
    try {
      await exportLogs(format);
    } catch (cause) {
      setError(cause);
    } finally {
      setExporting(null);
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <div className="page-header-row">
          <div>
            <h1>Logs</h1>
            <p>Recent application log entries. Export them for debugging or sharing.</p>
          </div>
          <div className="row" style={{ gap: '0.5rem' }}>
            <button
              className="ghost sm"
              type="button"
              onClick={() => handleExport('txt')}
              disabled={exporting !== null || logs.length === 0}
            >
              {exporting === 'txt' ? 'Exporting…' : 'Export .txt'}
            </button>
            <button
              className="ghost sm"
              type="button"
              onClick={() => handleExport('json')}
              disabled={exporting !== null || logs.length === 0}
            >
              {exporting === 'json' ? 'Exporting…' : 'Export .json'}
            </button>
          </div>
        </div>
      </header>
      {error ? (
        <ErrorState error={error} />
      ) : loading ? (
        <LoadingState />
      ) : (
        <div className="panel">
          <div className="panel-header">
            <h2>Application logs</h2>
            <span className="muted text-sm">{logs.length} entries</span>
          </div>
          <div className="panel-body">
            <CodeEditor
              label="Application logs"
              readOnly
              value={logs.map((entry) => `${entry.timestamp} ${entry.level} ${entry.message}`).join('\n')}
              onChange={() => undefined}
              rows={20}
            />
          </div>
        </div>
      )}
    </div>
  );
}
