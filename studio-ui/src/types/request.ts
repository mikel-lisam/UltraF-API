export type HttpMethod = 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE' | 'HEAD' | 'OPTIONS';

export interface KeyValue {
  id: string;
  key: string;
  value: string;
  enabled: boolean;
}

export interface RequestDefinition {
  id?: string;
  name: string;
  method: HttpMethod;
  url: string;
  headers: Record<string, string>;
  query: Record<string, string>;
  pathParameters: Record<string, string>;
  body?: unknown;
  authentication?: { type: 'none' | 'bearer' | 'basic' | 'apiKey'; token?: string; username?: string; password?: string; key?: string; value?: string };
}

export const emptyRequest = (): RequestDefinition => ({
  name: 'Untitled request', method: 'GET', url: '/', headers: {}, query: {}, pathParameters: {}, body: undefined,
});
