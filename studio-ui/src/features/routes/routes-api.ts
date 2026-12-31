import { apiClient } from '../../services/api-client';
import type { RouteInfo } from '../schemas/schema-types';

export function getRoutes() {
  return apiClient.get<RouteInfo[]>('/routes');
}
