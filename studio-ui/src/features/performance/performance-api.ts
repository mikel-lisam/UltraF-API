import { apiClient } from '../../services/api-client';

export interface PerformanceRunInput {
  request: {
    method: string;
    url: string;
    headers?: Record<string, string>;
    query?: Record<string, string>;
    body?: unknown;
  };
  virtual_users: number;
  duration: number;
  warmup?: number;
}

export interface PerformanceRunResult {
  method: string;
  url: string;
  total: number;
  passed: number;
  failed: number;
  avg_ms: number;
  p50: number;
  p95: number;
  p99: number;
  min_ms: number;
  max_ms: number;
  throughput: number;
  error_rate: number;
  duration_ms: number;
}

export function runPerformanceTest(input: PerformanceRunInput) {
  return apiClient.post<PerformanceRunResult>('/performance', input);
}
