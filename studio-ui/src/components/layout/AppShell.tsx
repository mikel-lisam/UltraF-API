import { useCallback, useState } from 'react';
import type { ReactNode } from 'react';
import { Sidebar } from './Sidebar';
import { Topbar } from './Topbar';
import { Breadcrumbs } from './Breadcrumbs';
import { WorkspaceSwitcher } from './WorkspaceSwitcher';
import { CommandPalette } from './CommandPalette';
import { ActivityPanel } from './ActivityPanel';
import { useKeyboardShortcuts } from '../../hooks/useKeyboardShortcuts';

export function AppShell({ children }: { children: ReactNode }) {
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [activityOpen, setActivityOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  useKeyboardShortcuts({
    onCommandPalette: useCallback(() => setPaletteOpen((open) => !open), []),
    onActivityToggle: useCallback(() => setActivityOpen((open) => !open), []),
  });

  return (
    <div className={`app-shell ${sidebarCollapsed ? 'app-shell-collapsed' : ''}`}>
      <Sidebar
        onOpenPalette={() => setPaletteOpen(true)}
        onToggleActivity={() => setActivityOpen((open) => !open)}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed((open) => !open)}
      />
      <div className="app-main">
        <Topbar onOpenPalette={() => setPaletteOpen(true)} />
        <div className="workspace-bar">
          <WorkspaceSwitcher />
        </div>
        <Breadcrumbs />
        <main>{children}</main>
      </div>
      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
      {activityOpen && <ActivityPanel onClose={() => setActivityOpen(false)} />}
    </div>
  );
}
