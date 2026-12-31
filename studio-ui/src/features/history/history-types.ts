export interface HistoryEntry {
  id?: number;
  action: string;
  actor?: string;
  resource?: string;
  created_at?: string;
  data?: unknown;
}
