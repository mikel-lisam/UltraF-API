export interface ActivityEvent { id?: number; action: string; actor?: string; resource?: string; created_at?: string; data?: unknown; elapsed_ms?: number; status_code?: number; }
export interface LogEntry { timestamp: string; level: string; message: string; }
