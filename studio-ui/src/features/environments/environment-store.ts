import { useCallback, useEffect, useState } from 'react';
import type { Environment, EnvironmentInput } from './environment-types';
import * as api from './environment-api';
import { errorMessage } from '../../utils/errors';

export function useEnvironmentStore() {
  const [environments, setEnvironments] = useState<Environment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<unknown>(null);
  const refresh = useCallback(async () => { setLoading(true); setError(null); try { setEnvironments(await api.listEnvironments()); } catch (cause) { setError(cause); } finally { setLoading(false); } }, []);
  useEffect(() => { void refresh(); }, [refresh]);
  const create = useCallback(async (input: EnvironmentInput) => { const environment = await api.createEnvironment(input); setEnvironments((items) => [...items, environment]); return environment; }, []);
  const update = useCallback(async (id: string, input: EnvironmentInput) => { const updated = await api.updateEnvironment(id, input); setEnvironments((items) => items.map((item) => (item.id === id ? updated : item))); return updated; }, []);
  const remove = useCallback(async (id: string) => { await api.deleteEnvironment(id); setEnvironments((items) => items.filter((item) => item.id !== id)); }, []);
  return { environments, loading, error: error ? errorMessage(error) : null, refresh, create, update, remove };
}
