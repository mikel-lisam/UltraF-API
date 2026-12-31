import type { ReactNode } from 'react';
import { usePermissions } from '../../hooks/usePermissions';
import type { Permission } from '../../types/studio';

export function PermissionGate({ permission, children, fallback = <p>You do not have permission to access this feature.</p> }: { permission: Permission; children: ReactNode; fallback?: ReactNode }) {
  const { can } = usePermissions();
  return can(permission) ? <>{children}</> : <>{fallback}</>;
}
