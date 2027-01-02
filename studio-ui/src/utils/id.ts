/**
 * Generate a unique id.  `crypto.randomUUID()` is only available in secure
 * contexts (https or localhost), so fall back to a random token when it is
 * missing — editors must keep working on plain-http LAN addresses too.
 */
export function newId(): string {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID();
  }
  return `id-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}
