import { apiClient } from '../../services/api-client';
import type { TestCase, TestRunRecord, TestRunResult } from './test-types';

export function listTests() { return apiClient.get<TestCase[]>('/tests'); }
export function getTest(id: string) { return apiClient.get<TestCase>(`/tests/${id}`); }
export function createTest(test: TestCase) { return apiClient.post<TestCase>('/tests', test); }
export function updateTest(id: string, test: TestCase) { return apiClient.put<TestCase>(`/tests/${id}`, test); }
export function deleteTest(id: string) { return apiClient.delete<{ deleted: boolean }>(`/tests/${id}`); }
export function runTest(id: string) { return apiClient.post<TestRunResult>(`/tests/${id}/run`); }
export function listTestRuns(limit = 100) { return apiClient.get<TestRunRecord[]>(`/runs?limit=${limit}`); }
