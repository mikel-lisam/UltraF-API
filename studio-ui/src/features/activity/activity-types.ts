export interface ActivityEvent { id?: number; action: string; actor?: string; resource?: string; created_at?: string; data?: unknown; }
export interface LogEntry { timestamp: string; level: string; message: string; }
