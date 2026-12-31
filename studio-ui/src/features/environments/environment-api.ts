import { apiClient } from '../../services/api-client';
import type { Environment, EnvironmentInput } from './environment-types';

export function listEnvironments() { return apiClient.get<Environment[]>('/environments'); }
export function getEnvironment(id: string) { return apiClient.get<Environment>(`/environments/${id}`); }
export function createEnvironment(environment: EnvironmentInput) { return apiClient.post<Environment>('/environments', environment); }
export function updateEnvironment(id: string, environment: EnvironmentInput) { return apiClient.put<Environment>(`/environments/${id}`, environment); }
export function deleteEnvironment(id: string) { return apiClient.delete<{ deleted: boolean }>(`/environments/${id}`); }
