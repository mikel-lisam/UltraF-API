import { useEffect, useState } from 'react';
import { getRoutes } from '../features/routes/routes-api';
import type { RouteInfo } from '../features/schemas/schema-types';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { EmptyState } from '../components/common/EmptyState';

const METHOD_COLORS: Record<string, string> = {
  GET: 'info',
  POST: 'success',
  PUT: 'warning',
  PATCH: 'warning',
  DELETE: 'error',
};

export function RoutesPage() {
  const [routes, setRoutes] = useState<RouteInfo[]>([]);
  const [error, setError] = useState<unknown>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getRoutes()
      .then(setRoutes)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="page">
      <header className="page-header">
        <h1>Routes</h1>
        <p>Registered routes discovered from your UltraF application.</p>
      </header>
      {error ? <ErrorState error={error} /> : loading ? <LoadingState /> : routes.length ? (
        <div className="panel">
          <div className="panel-body" style={{ padding: 0 }}>
            <ul className="resource-list">
              {routes.map((route) => (
                <li key={route.path + route.name}>
                  <div className="row" style={{ gap: '0.75rem' }}>
                    <span className="row" style={{ gap: '0.4rem', flexWrap: 'wrap' }}>
                      {route.methods.map((method) => (
                        <span key={method} className={`status-badge ${METHOD_COLORS[method] ?? ''}`}>
                          {method}
                        </span>
                      ))}
                    </span>
                    <code className="text-mono">{route.path}</code>
                  </div>
                  <span className="muted text-sm">{route.name}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      ) : <EmptyState title="No routes" description="No routes were discovered from the application." />}
    </div>
  );
}
