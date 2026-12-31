import type { RouteInfo } from '../schemas/schema-types';

export type { RouteInfo };

export interface RouteGroup {
  group: string;
  routes: RouteInfo[];
}

export interface OpenApiDocument {
  openapi: string;
  info: { title: string; version: string; description?: string };
  paths: Record<string, Record<string, unknown>>;
  components?: Record<string, unknown>;
}
