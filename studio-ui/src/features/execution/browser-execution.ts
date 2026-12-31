import type { RequestDefinition } from '../../types/request';
import { executeRequest } from './execution-api';

export function executeBrowser(request: RequestDefinition) { return executeRequest(request, 'browser'); }
export function isBrowserExecutionSupported(): boolean { return typeof window !== 'undefined' && 'fetch' in window; }
