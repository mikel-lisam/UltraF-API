import { apiClient } from '../../services/api-client';
import type { Collection, CollectionInput } from './collection-types';

export function listCollections() { return apiClient.get<Collection[]>('/collections'); }
export function getCollection(id: string) { return apiClient.get<Collection>(`/collections/${id}`); }
export function createCollection(collection: CollectionInput) { return apiClient.post<Collection>('/collections', collection); }
export function updateCollection(id: string, collection: CollectionInput) { return apiClient.put<Collection>(`/collections/${id}`, collection); }
export function deleteCollection(id: string) { return apiClient.delete<{ deleted: boolean }>(`/collections/${id}`); }
