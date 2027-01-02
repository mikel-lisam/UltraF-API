import { useMemo, useState } from 'react';
import { RequestEditor } from '../components/request/RequestEditor';
import { ResponseViewer } from '../components/response/ResponseViewer';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';
import { LoadingState } from '../components/common/LoadingState';
import { SearchInput } from '../components/common/SearchInput';
import { useExplorerStore } from '../features/explorer/explorer-store';
import type { RouteInfo } from '../features/explorer/explorer-types';
import type { RequestDefinition } from '../types/request';
import { emptyRequest } from '../types/request';
import { useExecution } from '../hooks/useExecution';
import { useEnvironments } from '../hooks/useEnvironments';

const METHOD_COLORS: Record<string, string> = {
  GET: 'success', POST: 'info', PUT: 'warning', PATCH: 'warning', DELETE: 'danger', OPTIONS: 'muted', HEAD: 'muted',
};

function groupRoutes(routes: RouteInfo[], search: string): Map<string, RouteInfo[]> {
  const filtered = routes.filter((route) =>
    !search || route.path.toLowerCase().includes(search.toLowerCase()),
  );
  const groups = new Map<string, RouteInfo[]>();
  for (const route of filtered) {
    const parts = route.path.split('/').filter(Boolean);
    const group = parts.length > 1 ? `/${parts[0]}` : 'root';
    const existing = groups.get(group);
    if (existing) existing.push(route);
    else groups.set(group, [route]);
  }
  return groups;
}

export function ExplorerPage() {
  const { routes, loading, error } = useExplorerStore();
  const [request, setRequest] = useState<RequestDefinition>(emptyRequest());
  const [search, setSearch] = useState('');
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const execution = useExecution();
  const environments = useEnvironments();
  const [environmentId, setEnvironmentId] = useState('');

  const groups = useMemo(() => groupRoutes(routes, search), [routes, search]);

  const loadRoute = (route: RouteInfo, method: string) => {
    setRequest({
      ...emptyRequest(),
      method: method as RequestDefinition['method'],
      url: route.path,
      name: `${method} ${route.path}`,
    });
    setSelectedId(`${method} ${route.path}`);
  };

  const send = async () => {
    await execution.execute(request, 'native', environmentId || undefined);
  };

  return (
    <div className="page">
      <header className="page-header">
        <div className="page-header-row">
          <div>
            <h1>API Explorer</h1>
            <p>Discover endpoints, inspect routes, and send requests against your application.</p>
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
            <span className="connection-status">
              <span className="connection-dot" /> {routes.length} routes
            </span>
          </div>
        </div>
      </header>

      <div className="editor-layout">
        <div className="panel" style={{ display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          <div className="panel-header">
            <h2>API Registry</h2>
          </div>
          <div className="panel-body" style={{ flex: 1, overflowY: 'auto', maxHeight: '40rem' }}>
            <SearchInput value={search} onChange={setSearch} placeholder="Search routes…" />
            {loading ? (
              <LoadingState label="Loading routes…" />
            ) : error ? (
              <ErrorState error={error} />
            ) : routes.length === 0 ? (
              <EmptyState title="No routes" description="Define routes on your application to see them here." />
            ) : (
              <div className="explorer-registry">
                {[...groups.entries()].map(([group, groupRoutes]) => (
                  <div key={group} className="explorer-group">
                    <h3 className="explorer-group-title">{group}</h3>
                    {groupRoutes.map((route) => (
                      <div key={`${route.path}-${route.methods.join(',')}`} className="explorer-route-item">
                        <div className="explorer-route-path">{route.path}</div>
                        <div className="row" style={{ gap: '0.4rem' }}>
                          {route.methods.map((method) => (
                            <button
                              key={method}
                              className={`badge ${METHOD_COLORS[method] ?? 'muted'}`}
                              type="button"
                              onClick={() => loadRoute(route, method)}
                            >
                              {method}
                            </button>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div>
          {error && <ErrorState error={error} />}
          <RequestEditor
            request={request}
            onChange={setRequest}
            onSend={send}
            sending={execution.loading}
          />
          <div className="panel" style={{ marginTop: '1rem' }}>
            <div className="panel-header">
              <h2>Response</h2>
            </div>
            <div className="panel-body">
              {execution.result ? (
                <ResponseViewer response={execution.result} />
              ) : (
                <EmptyState title="No response" description="Send a request to inspect the response." />
              )}
            </div>
          </div>
        </div>
      </div>
      {selectedId && (
        <p className="muted text-sm" style={{ marginTop: '0.75rem' }}>Loaded: {selectedId}</p>
      )}
    </div>
  );
}
