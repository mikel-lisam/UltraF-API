import { describe, expect, it } from 'vitest';
import { maskSecret, redactSecrets } from '../../services/secret-redaction';

describe('secret redaction', () => {
  it('redacts sensitive keys recursively', () => {
    expect(redactSecrets({ authorization: 'secret', nested: { password: 'secret', name: 'Ada' } })).toEqual({ authorization: '[REDACTED]', nested: { password: '[REDACTED]', name: 'Ada' } });
  });
  it('masks secrets', () => {
    expect(maskSecret('secret')).toContain('•');
    expect(maskSecret('')).toBe('');
  });
});
