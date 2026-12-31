import { apiClient } from '../../services/api-client';
import { authHeaders } from '../../services/auth-service';
import type { ActivityEvent, LogEntry } from './activity-types';

export function getActivity(limit = 100) { return apiClient.get<ActivityEvent[]>(`/history?limit=${limit}`); }
export function getLogs() { return apiClient.get<LogEntry[]>('/logs'); }

/**
 * Download a snapshot of captured server logs.
 * Uses a direct fetch so the blob (with its content-disposition header)
 * is handled correctly, bypassing the JSON-parsing request pipeline.
 */
export async function exportLogs(format: 'json' | 'txt'): Promise<void> {
  const headers = new Headers(authHeaders());
  const response = await fetch(`/studio/logs/export?format=${format}`, { headers });
  if (!response.ok) {
    const text = await response.text();
    let detail = text;
    try {
      const parsed = JSON.parse(text);
      if (parsed && typeof parsed.detail === 'string') detail = parsed.detail;
    } catch {
      /* keep raw text */
    }
    throw new Error(detail || `Failed to export logs (${response.status})`);
  }
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const extension = format === 'json' ? 'json' : 'txt';
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = `ultraf-server-logs.${extension}`;
  anchor.click();
  URL.revokeObjectURL(url);
}
