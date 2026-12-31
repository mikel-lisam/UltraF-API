import type { Collection } from '../types/collection';
import type { Environment } from '../types/environment';
import type { TestCase } from '../types/testing';
import { downloadJson } from '../utils/download';

export function exportCollection(collection: Collection): void { downloadJson(collection, `${collection.name || 'collection'}.json`); }
export function exportEnvironment(environment: Environment): void { downloadJson(environment, `${environment.name || 'environment'}.json`); }
export function exportTest(test: TestCase): void { downloadJson(test, `${test.name || 'test'}.json`); }
export function exportStudioBackup(value: unknown): void { downloadJson({ format: 'ultraf-studio-backup', version: 1, data: value }, 'ultraf-studio-backup.json'); }
