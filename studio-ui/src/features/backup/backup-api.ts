import { apiClient } from '../../services/api-client';

export interface StudioExportPayload {
  format: string;
  version: number;
  collections: unknown[];
  environments: unknown[];
  requests: unknown[];
  tests: unknown[];
}

export interface ImportSummary {
  imported: {
    collections: number;
    environments: number;
    requests: number;
    tests: number;
  };
}

export function exportStudioData() {
  return apiClient.get<StudioExportPayload>('/export');
}

export function importStudioData(payload: StudioExportPayload) {
  return apiClient.post<ImportSummary>('/import', payload);
}

export function createBackup() {
  return apiClient.post<{ created: boolean; path: string }>('/backups');
}

export function restoreBackup(path: string) {
  return apiClient.post<{ restored: boolean }>('/backups/restore', { path });
}
