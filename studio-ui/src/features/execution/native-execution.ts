import type { RequestDefinition } from '../../types/request';
import type { ExecutionResult } from '../../types/response';
import { executeRequest } from './execution-api';

export function executeNative(request: RequestDefinition) { return executeRequest(request, 'native'); }
export function nativeResultToResponse(result: ExecutionResult) {
  let body: unknown = result.body;
  try { body = JSON.parse(result.body); } catch { /* text response */ }
  return { status: result.status_code, headers: result.headers, body, text: result.body, durationMs: result.elapsed_ms, sizeBytes: new Blob([result.body]).size };
}
