import { apiClient } from '../../services/api-client';
import type { RequestDefinition } from '../../types/request';
import type { ExecutionResult } from '../../types/response';

export type ExecutionMode = 'native' | 'browser';
export function executeRequest(request: RequestDefinition, mode: ExecutionMode = 'native', environmentId?: string) {
  // The environment id is resolved server-side so its variables are
  // substituted by the executor without the client re-sending secrets it
  // does not display.
  return apiClient.post<ExecutionResult>('/execute', {
    ...request,
    execution_mode: mode,
    ...(environmentId ? { environment_id: environmentId } : {}),
  });
}
export function getExecutionHistory(limit = 100) { return apiClient.get<ExecutionResult[]>(`/history?limit=${limit}`); }
