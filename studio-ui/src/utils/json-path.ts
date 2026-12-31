export function getJsonPath(value: unknown, path: string): unknown {
  if (!path || path === '$') return value;
  const parts = path.replace(/^\$\.?/, '').split('.').filter(Boolean);
  let current = value as unknown;
  for (const part of parts) {
    if (current === null || current === undefined) return undefined;
    if (Array.isArray(current) && /^\d+$/.test(part)) current = current[Number(part)];
    else if (typeof current === 'object') current = (current as Record<string, unknown>)[part];
    else return undefined;
  }
  return current;
}

export function setJsonPath(value: unknown, path: string, next: unknown): unknown {
  if (!path || path === '$') return next;
  const parts = path.replace(/^\$\.?/, '').split('.').filter(Boolean);
  const root = Array.isArray(value) ? [...value] : { ...(value as Record<string, unknown> | null) };
  let current: Record<string, unknown> | unknown[] = root as Record<string, unknown> | unknown[];
  parts.forEach((part, index) => {
    const key: string | number = Array.isArray(current) && /^\d+$/.test(part) ? Number(part) : part;
    if (index === parts.length - 1) (current as Record<string | number, unknown>)[key] = next;
    else {
      const container = current as Record<string | number, unknown>;
      if (typeof container[key] !== 'object' || container[key] === null) container[key] = /^\d+$/.test(parts[index + 1]) ? [] : {};
      current = container[key] as Record<string, unknown> | unknown[];
    }
  });
  return root;
}
