const sensitive = /(password|token|secret|authorization|cookie|api[_-]?key|credential)/i;

export function isSensitiveKey(key: string): boolean { return sensitive.test(key); }

export function maskSecret(value: string, visible = 4): string {
  if (!value) return '';
  if (value.length <= visible) return '•'.repeat(value.length);
  return `${value.slice(0, visible)}${'•'.repeat(Math.max(4, value.length - visible))}`;
}

export function redactSecrets<T>(value: T): T {
  if (Array.isArray(value)) return value.map((item) => redactSecrets(item)) as T;
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value as Record<string, unknown>).map(([key, item]) => [key, isSensitiveKey(key) ? '[REDACTED]' : redactSecrets(item)])) as T;
  }
  return value;
}
