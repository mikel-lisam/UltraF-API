import { useState } from 'react';
import { RequestEditor } from '../components/request/RequestEditor';
import { ResponseViewer } from '../components/response/ResponseViewer';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';
import { emptyRequest } from '../types/request';
import type { RequestDefinition } from '../types/request';
import type { ExecutionMode } from '../features/execution/execution-api';
import { useExecution } from '../hooks/useExecution';
import { useEnvironments } from '../hooks/useEnvironments';

export function ClientPage() {
  const [request, setRequest] = useState<RequestDefinition>(emptyRequest());
  const [mode, setMode] = useState<ExecutionMode>('native');
  const [environmentId, setEnvironmentId] = useState('');
  const execution = useExecution();
  const environments = useEnvironments();

  const send = async () => {
    await execution.execute(request, mode, environmentId || undefined);
  };

  return (
    <div className="page">
      <header className="page-header">
        <div className="page-header-row">
          <div>
            <h1>API Client</h1>
            <p>Build, send, and inspect HTTP requests against your application.</p>
          </div>
          <div className="row" style={{ gap: '0.5rem' }}>
            <label className="row text-sm muted" style={{ gap: '0.4rem' }}>
              Environment
              <select
                value={environmentId}
                onChange={(event) => setEnvironmentId(event.target.value)}
                style={{ width: 'auto' }}
                aria-label="Active environment"
              >
                <option value="">No environment</option>
                {environments.environments.map((environment) => (
                  <option key={environment.id} value={environment.id}>{environment.name}</option>
                ))}
              </select>
            </label>
            <label className="row text-sm muted" style={{ gap: '0.4rem' }}>
              Mode
              <select
                value={mode}
                onChange={(event) => setMode(event.target.value as ExecutionMode)}
                style={{ width: 'auto' }}
              >
                <option value="native">Native</option>
                <option value="browser">Browser</option>
              </select>
            </label>
          </div>
        </div>
      </header>

      {execution.error && <ErrorState error={execution.error} />}

      <div className="editor-layout">
        <RequestEditor
          request={request}
          onChange={setRequest}
          onSend={send}
          sending={execution.loading}
        />
        {execution.result ? (
          <ResponseViewer response={execution.result} />
        ) : (
          <EmptyState title="No response yet" description="Send a request to inspect the response here." />
        )}
      </div>
    </div>
  );
}
