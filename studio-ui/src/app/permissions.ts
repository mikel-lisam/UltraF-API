import type { Permission } from '../types/studio';

export const defaultPermissions: Permission[] = ['collections:read', 'collections:write', 'environments:read', 'environments:write', 'execution:run', 'tests:write'];
export function hasPermission(permissions: Permission[], required: Permission): boolean { return permissions.includes(required) || permissions.includes('admin'); }
export function can(permissions: Permission[], ...required: Permission[]): boolean { return required.every((permission) => hasPermission(permissions, permission)); }
