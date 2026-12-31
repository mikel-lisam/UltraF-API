import { apiClient } from '../../services/api-client';
import type { HistoryEntry } from './history-types';

export function getHistory(limit = 100) {
  return apiClient.get<HistoryEntry[]>(`/history?limit=${limit}`);
}
