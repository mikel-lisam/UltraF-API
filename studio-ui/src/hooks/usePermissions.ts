import { useContext } from 'react';
import { PermissionContext } from '../app/providers';
import { hasPermission } from '../app/permissions';
import type { Permission } from '../types/studio';

export function usePermissions() {
  const { permissions, setPermissions } = useContext(PermissionContext);
  return { permissions, setPermissions, can: (permission: Permission) => hasPermission(permissions, permission) };
}
