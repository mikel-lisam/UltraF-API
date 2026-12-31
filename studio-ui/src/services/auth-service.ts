import { apiClient } from './api-client';

const TOKEN_KEY = 'ultraf_studio_token';
const CSRF_KEY = 'ultraf_studio_csrf';

export interface StudioAuth {
  accessToken: string;
  csrfToken?: string;
}

export function getAuth(): StudioAuth | null {
  const accessToken = localStorage.getItem(TOKEN_KEY);
  if (!accessToken) return null;
  const csrfToken = localStorage.getItem(CSRF_KEY) || undefined;
  return { accessToken, csrfToken };
}

export function isAuthenticated(): boolean {
  return Boolean(localStorage.getItem(TOKEN_KEY));
}

export function saveAuth(auth: StudioAuth): void {
  localStorage.setItem(TOKEN_KEY, auth.accessToken);
  if (auth.csrfToken) {
    localStorage.setItem(CSRF_KEY, auth.csrfToken);
  } else {
    localStorage.removeItem(CSRF_KEY);
  }
}

export function clearAuth(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(CSRF_KEY);
}

export function authHeaders(): Record<string, string> {
  const auth = getAuth();
  if (!auth) return {};
  const headers: Record<string, string> = { authorization: `Bearer ${auth.accessToken}` };
  if (auth.csrfToken) headers['x-csrf-token'] = auth.csrfToken;
  return headers;
}

interface TokenResponse {
  access_token?: string;
  token_type?: string;
  csrf_token?: string;
  detail?: string;
}

/** Log in to Studio and persist the bearer + CSRF tokens. */
export async function login(username: string, password: string): Promise<void> {
  const data = await apiClient.post<TokenResponse>('/auth/token', { username, password });
  if (!data.access_token) {
    throw new Error(data.detail || 'Login failed');
  }
  saveAuth({ accessToken: data.access_token, csrfToken: data.csrf_token });
}

export function logout(): void {
  clearAuth();
}
