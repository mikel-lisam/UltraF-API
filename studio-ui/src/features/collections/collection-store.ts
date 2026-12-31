import { useCallback, useEffect, useState } from 'react';
import type { Collection, CollectionInput } from './collection-types';
import * as api from './collection-api';
import { errorMessage } from '../../utils/errors';

export function useCollectionStore() {
  const [collections, setCollections] = useState<Collection[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<unknown>(null);
  const refresh = useCallback(async () => {
    setLoading(true); setError(null);
    try { setCollections(await api.listCollections()); } catch (cause) { setError(cause); } finally { setLoading(false); }
  }, []);
  useEffect(() => { void refresh(); }, [refresh]);
  const create = useCallback(async (input: CollectionInput) => { const collection = await api.createCollection(input); setCollections((items) => [...items, collection]); return collection; }, []);
  const remove = useCallback(async (id: string) => { await api.deleteCollection(id); setCollections((items) => items.filter((item) => item.id !== id)); }, []);
  return { collections, loading, error: error ? errorMessage(error) : null, refresh, create, remove };
}
