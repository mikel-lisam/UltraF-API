import type { RequestDefinition } from '../types/request';

export function isValidJson(value: string): boolean {
  try { JSON.parse(value); return true; } catch { return false; }
}

export function validateUrl(value: string): string | null {
  if (!value.trim()) return 'URL is required';
  try {
    const parsed = new URL(value, 'http://studio.local');
    if (!['http:', 'https:'].includes(parsed.protocol) && !value.startsWith('/')) return 'Use an HTTP(S) or relative URL';
    return null;
  } catch { return 'Enter a valid URL'; }
}

export function validateHeaders(headers: Record<string, string>): string[] {
  return Object.entries(headers).flatMap(([key, value]) => {
    if (!key.trim() || key.includes(':')) return [`Invalid header name: ${key}`];
    if (value.includes('\n') || value.includes('\r')) return [`Invalid header value: ${key}`];
    return [];
  });
}

export function validateRequest(request: RequestDefinition): string[] {
  const errors = validateHeaders(request.headers);
  const urlError = validateUrl(request.url);
  if (urlError) errors.push(urlError);
  if (!request.name.trim()) errors.push('Request name is required');
  return errors;
}
