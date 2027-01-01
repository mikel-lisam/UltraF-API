import { useEffect, useState } from 'react';
import { getRoutes } from '../features/routes/routes-api';
import type { RouteInfo } from '../features/schemas/schema-types';

export function useRoutes() {
  const [routes, setRoutes] = useState<RouteInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<unknown>(null);

  useEffect(() => {
    getRoutes()
      .then(setRoutes)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  return { routes, loading, error };
}
