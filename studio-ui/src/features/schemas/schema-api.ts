import { apiClient } from '../../services/api-client';
import type { RouteInfo, SchemaDocument } from './schema-types';

export function getSchema() { return apiClient.get<SchemaDocument>('/openapi.json'); }
export function getRoutes() { return apiClient.get<RouteInfo[]>('/routes'); }
