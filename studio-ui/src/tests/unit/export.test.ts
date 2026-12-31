import { describe, expect, it } from 'vitest';
import { importCollection, importEnvironment } from '../../services/import-service';

describe('Studio import/export', () => {
  it('imports a collection', () => {
    const collection = importCollection(JSON.stringify({ name: 'Demo', requests: [{ name: 'Health', method: 'GET', url: '/health', headers: {}, query: {}, pathParameters: {} }] }));
    expect(collection.requests).toHaveLength(1);
  });
  it('imports an environment', () => {
    expect(importEnvironment('{"name":"dev","variables":{"HOST":"localhost"}}').variables.HOST).toBe('localhost');
  });
});
