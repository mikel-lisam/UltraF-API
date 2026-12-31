import { apiClient } from '../../services/api-client';
import type { RequestDefinition } from '../../types/request';
import type { ExecutionResult } from '../../types/response';

export type ExecutionMode = 'native' | 'browser';
export function executeRequest(request: RequestDefinition, mode: ExecutionMode = 'native') {
  return apiClient.post<ExecutionResult>('/execute', { ...request, execution_mode: mode });
}
export function getExecutionHistory(limit = 100) { return apiClient.get<ExecutionResult[]>(`/history?limit=${limit}`); }
