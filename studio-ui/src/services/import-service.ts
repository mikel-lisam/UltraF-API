import type { Collection } from '../types/collection';
import type { Environment } from '../types/environment';
import type { TestCase } from '../types/testing';
import { validateRequest } from '../utils/validation';

function parse<T>(content: string): T {
  try { return JSON.parse(content) as T; } catch { throw new Error('Invalid JSON file'); }
}

export function importCollection(content: string): Collection {
  const value = parse<Collection>(content);
  if (!value.name || !Array.isArray(value.requests)) throw new Error('Invalid collection');
  value.requests.forEach((request) => { const errors = validateRequest(request); if (errors.length) throw new Error(errors.join(', ')); });
  return value;
}

export function importEnvironment(content: string): Environment {
  const value = parse<Environment>(content);
  if (!value.name || !value.variables || typeof value.variables !== 'object') throw new Error('Invalid environment');
  return value;
}

export function importTest(content: string): TestCase {
  const value = parse<TestCase>(content);
  if (!value.name || !value.request || !Array.isArray(value.assertions)) throw new Error('Invalid test');
  return value;
}

export function importBackup(content: string): unknown {
  const value = parse<{ format?: string; data?: unknown }>(content);
  if (value.format !== 'ultraf-studio-backup') throw new Error('Invalid Studio backup');
  return value.data;
}
