import { describe, expect, it } from 'vitest';
import { isValidJson, validateHeaders, validateUrl } from '../../utils/validation';

describe('validation', () => {
  it('validates JSON and URLs', () => {
    expect(isValidJson('{"ok":true}')).toBe(true);
    expect(isValidJson('{')).toBe(false);
    expect(validateUrl('/health')).toBeNull();
    expect(validateUrl('')).toBe('URL is required');
  });
  it('rejects invalid headers', () => {
    expect(validateHeaders({ 'x-test': 'ok' })).toEqual([]);
    expect(validateHeaders({ 'bad:name': 'value' })).not.toEqual([]);
  });
});
