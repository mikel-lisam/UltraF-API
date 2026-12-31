import { describe, expect, it } from 'vitest';
import { extractVariables, interpolateVariables, mergeVariables } from '../../utils/variables';

describe('variables', () => {
  it('interpolates and extracts variables', () => {
    expect(interpolateVariables('https://{{host}}/users/{{id}}', { host: 'example.com', id: '42' })).toBe('https://example.com/users/42');
    expect(extractVariables('{{first}}/{{second}}')).toEqual(['first', 'second']);
  });
  it('merges variables from left to right', () => {
    expect(mergeVariables({ a: '1', b: '1' }, { b: '2' })).toEqual({ a: '1', b: '2' });
  });
});
