export function interpolateVariables(value: string, variables: Record<string, string>): string {
  return value.replace(/\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}/g, (match, key: string) => variables[key] ?? match);
}

export function interpolateDeep<T>(value: T, variables: Record<string, string>): T {
  if (typeof value === 'string') return interpolateVariables(value, variables) as T;
  if (Array.isArray(value)) return value.map((item) => interpolateDeep(item, variables)) as T;
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value as Record<string, unknown>).map(([key, item]) => [key, interpolateDeep(item, variables)])) as T;
  }
  return value;
}

export function extractVariables(template: string): string[] {
  return Array.from(template.matchAll(/\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}/g)).map((match) => match[1]);
}

export function mergeVariables(...sources: Record<string, string>[]): Record<string, string> {
  return Object.assign({}, ...sources);
}
