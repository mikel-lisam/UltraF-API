import type { ApiErrorShape } from '../types/api';
import { authHeaders, clearAuth } from './auth-service';

export class ApiError extends Error {
  status: number;
  details?: ApiErrorShape;
  constructor(status: number, message: string, details?: ApiErrorShape) {
    super(message); this.name = 'ApiError'; this.status = status; this.details = details;
  }
}

export class ApiClient {
  constructor(public baseUrl = '/studio') {}

  async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const headers = new Headers(init.headers);
    for (const [key, value] of Object.entries(authHeaders())) {
      headers.set(key, value);
    }
    if (init.body && !headers.has('content-type')) headers.set('content-type', 'application/json');
    const response = await fetch(`${this.baseUrl}${path}`, { ...init, headers });
    const text = await response.text();
    let data: unknown = null;
    if (text) {
      try { data = JSON.parse(text); } catch { data = text; }
    }
    if (!response.ok) {
      if (response.status === 401) {
        // The session expired or was rejected; drop stored credentials so the
        // UI can fall back to the login screen.
        clearAuth();
      }
      const details = data && typeof data === 'object' ? data as ApiErrorShape : undefined;
      throw new ApiError(response.status, details?.detail ? String(details.detail) : `Request failed (${response.status})`, details);
    }
    return data as T;
  }

  get<T>(path: string): Promise<T> { return this.request<T>(path); }
  post<T>(path: string, body?: unknown): Promise<T> { return this.request<T>(path, { method: 'POST', body: body === undefined ? undefined : JSON.stringify(body) }); }
  put<T>(path: string, body?: unknown): Promise<T> { return this.request<T>(path, { method: 'PUT', body: body === undefined ? undefined : JSON.stringify(body) }); }
  delete<T>(path: string): Promise<T> { return this.request<T>(path, { method: 'DELETE' }); }
}

export const apiClient = new ApiClient();
