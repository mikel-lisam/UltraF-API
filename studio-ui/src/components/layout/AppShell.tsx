import type { ReactNode } from 'react';
import { Sidebar } from './Sidebar';
import { Topbar } from './Topbar';
import { Breadcrumbs } from './Breadcrumbs';
import { WorkspaceSwitcher } from './WorkspaceSwitcher';

export function AppShell({ children }: { children: ReactNode }) {
  return <div className="app-shell"><Sidebar /><div className="app-main"><Topbar /><div className="workspace-bar"><WorkspaceSwitcher /></div><Breadcrumbs /><main>{children}</main></div></div>;
}
