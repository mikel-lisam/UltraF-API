import type { RequestDefinition } from './request';

export interface Collection {
  id: string;
  name: string;
  description?: string;
  requests: RequestDefinition[];
  updated_at?: string;
}

export type CollectionInput = Omit<Collection, 'id'> & { id?: string };
