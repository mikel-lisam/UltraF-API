import { useCallback, useEffect, useState } from 'react';
import * as api from './explorer-api';
import type { RouteInfo } from './explorer-types';
import { errorMessage } from '../../utils/errors';

export function useExplorerStore() {
  const [routes, setRoutes] = useState<RouteInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      setRoutes(await api.getRoutes());
      setError(null);
    } catch (cause) {
      setError(errorMessage(cause));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return { routes, loading, error, refresh };
}
