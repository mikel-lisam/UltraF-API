import { useCallback, useEffect, useState } from 'react';
import type { TestCase, TestRunResult } from './test-types';
import * as api from './test-api';
import { errorMessage } from '../../utils/errors';

export function useTestStore() {
  const [tests, setTests] = useState<TestCase[]>([]);
  const [results, setResults] = useState<TestRunResult[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const refresh = useCallback(async () => { setLoading(true); try { setTests(await api.listTests()); setError(null); } catch (cause) { setError(errorMessage(cause)); } finally { setLoading(false); } }, []);
  useEffect(() => { void refresh(); }, [refresh]);
  const create = useCallback(async (test: TestCase) => { const created = await api.createTest(test); setTests((items) => [...items, created]); return created; }, []);
  const update = useCallback(async (id: string, test: TestCase) => { const updated = await api.updateTest(id, test); setTests((items) => items.map((item) => (item.id === id ? updated : item))); return updated; }, []);
  const run = useCallback(async (id: string) => { const result = await api.runTest(id); setResults((items) => [...items, result]); return result; }, []);
  return { tests, results, loading, error, refresh, create, update, run };
}
