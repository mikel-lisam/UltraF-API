export interface EnvironmentVariable {
  key: string;
  value: string;
  secret: boolean;
}

export interface Environment {
  id: string;
  name: string;
  variables: Record<string, string>;
  updated_at?: string;
}

export type EnvironmentInput = Omit<Environment, 'id'> & { id?: string };
