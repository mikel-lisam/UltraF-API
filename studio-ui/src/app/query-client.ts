export class QueryClient {
  private cache = new Map<string, unknown>();
  setQueryData<T>(key: string, value: T): T { this.cache.set(key, value); return value; }
  getQueryData<T>(key: string): T | undefined { return this.cache.get(key) as T | undefined; }
  invalidateQueries(prefix = ''): void { if (!prefix) this.cache.clear(); else for (const key of this.cache.keys()) if (key.startsWith(prefix)) this.cache.delete(key); }
  async fetchQuery<T>(key: string, fetcher: () => Promise<T>): Promise<T> { const value = await fetcher(); this.setQueryData(key, value); return value; }
}

export const queryClient = new QueryClient();
