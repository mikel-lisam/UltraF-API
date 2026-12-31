export interface ApiErrorShape {
  detail?: unknown;
  message?: string;
}

export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
}

export interface StudioSettings {
  enabled: boolean;
  authentication_required: boolean;
  browser_execution_enabled: boolean;
  native_execution_enabled: boolean;
}
