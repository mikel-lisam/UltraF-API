export type Permission = 'collections:read' | 'collections:write' | 'environments:read' | 'environments:write' | 'execution:run' | 'tests:write' | 'settings:write' | 'admin';

export interface Workspace {
  id: string;
  name: string;
  permissions: Permission[];
}

export interface StudioUser {
  id: string;
  name: string;
  roles: string[];
  workspace: Workspace;
}
