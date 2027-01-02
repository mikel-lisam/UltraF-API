import type { RequestDefinition } from './request';

export type AssertionType = 'status' | 'json' | 'json_path' | 'header' | 'text';
export type AssertionOperator = 'equals' | 'not_equals' | 'contains' | 'greater_than' | 'less_than';

export interface TestAssertion {
  id: string;
  type: AssertionType;
  expected: unknown;
  path?: string;
  operator: AssertionOperator;
}

export interface TestCase {
  id?: string;
  name: string;
  request: RequestDefinition;
  assertions: TestAssertion[];
  variables?: Record<string, string>;
}

export interface TestRunRecord {
  id?: number;
  created_at?: string;
  name: string;
  passed: boolean;
  error?: string | null;
  assertions?: number;
}

export interface TestRunResult {
  name: string;
  passed: boolean;
  error?: string | null;
  assertions?: number;
  response?: {
    status_code: number;
    headers: Record<string, string>;
    body: string;
    elapsed_ms: number;
    error?: string | null;
    request_id?: string | null;
  } | null;
}
