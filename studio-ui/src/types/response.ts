export interface StudioResponse {
  status: number;
  statusText?: string;
  headers: Record<string, string>;
  body: unknown;
  text: string;
  durationMs: number;
  sizeBytes: number;
  cookies?: Record<string, string>;
}

export interface ExecutionResult {
  status_code: number;
  headers: Record<string, string>;
  body: string;
  elapsed_ms: number;
  error?: string | null;
  request_id?: string | null;
}
