import { apiClient } from '../../services/api-client';
import type { ActivityEvent, LogEntry } from './activity-types';

export function getActivity(limit = 100) { return apiClient.get<ActivityEvent[]>(`/history?limit=${limit}`); }
export function getLogs() { return apiClient.get<LogEntry[]>('/logs'); }
