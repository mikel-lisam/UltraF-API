const sensitive = /(password|token|secret|authorization|cookie|api[_-]?key|credential)/i;

export function isSensitiveKey(key: string): boolean { return sensitive.test(key); }

export function maskSecret(value: string): string {
  if (!value) return '';
  // Never reveal any characters of the secret — only that one exists.
  return '•'.repeat(Math.min(Math.max(value.length, 4), 12));
}

export function redactSecrets<T>(value: T): T {
  if (Array.isArray(value)) return value.map((item) => redactSecrets(item)) as T;
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value as Record<string, unknown>).map(([key, item]) => [key, isSensitiveKey(key) ? '[REDACTED]' : redactSecrets(item)])) as T;
  }
  return value;
}
