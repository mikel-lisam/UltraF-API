import { apiClient } from '../../services/api-client';
import type { RouteInfo, OpenApiDocument } from './explorer-types';

export function getRoutes() {
  return apiClient.get<RouteInfo[]>('/routes');
}

export function getOpenApiDocument() {
  return apiClient.get<OpenApiDocument>('/openapi.json');
}
