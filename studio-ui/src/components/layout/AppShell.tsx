import { useCallback, useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { Sidebar } from './Sidebar';
import { Topbar } from './Topbar';
import { Breadcrumbs } from './Breadcrumbs';
import { WorkspaceSwitcher } from './WorkspaceSwitcher';
import { CommandPalette } from './CommandPalette';
import { ActivityPanel } from './ActivityPanel';
import { useKeyboardShortcuts } from '../../hooks/useKeyboardShortcuts';

const DESKTOP_NAV_QUERY = '(min-width: 769px)';

export function AppShell({ children }: { children: ReactNode }) {
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [activityOpen, setActivityOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const closeMobileNav = useCallback(() => setMobileNavOpen(false), []);

  useKeyboardShortcuts({
    onCommandPalette: useCallback(() => setPaletteOpen((open) => !open), []),
    onActivityToggle: useCallback(() => setActivityOpen((open) => !open), []),
  });

  // The mobile drawer is a small-viewport pattern only. Close it when the
  // viewport grows into the tablet/desktop layouts, and let Escape dismiss
  // it without depending on the overlay being present.
  useEffect(() => {
    if (!mobileNavOpen) return;

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') closeMobileNav();
    };
    const desktopQuery = window.matchMedia?.(DESKTOP_NAV_QUERY);
    const onViewportChange = (event: MediaQueryListEvent) => {
      if (event.matches) closeMobileNav();
    };

    window.addEventListener('keydown', onKeyDown);
    desktopQuery?.addEventListener('change', onViewportChange);
    return () => {
      window.removeEventListener('keydown', onKeyDown);
      desktopQuery?.removeEventListener('change', onViewportChange);
    };
  }, [mobileNavOpen, closeMobileNav]);

  const shellClassName = [
    'app-shell',
    sidebarCollapsed ? 'app-shell-collapsed' : '',
    mobileNavOpen ? 'app-shell-nav-open' : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <div className={shellClassName}>
      <Sidebar
        onOpenPalette={() => {
          closeMobileNav();
          setPaletteOpen(true);
        }}
        onToggleActivity={() => {
          closeMobileNav();
          setActivityOpen((open) => !open);
        }}
        collapsed={sidebarCollapsed && !mobileNavOpen}
        onToggleCollapse={() => setSidebarCollapsed((collapsed) => !collapsed)}
        mobileOpen={mobileNavOpen}
        onNavigate={closeMobileNav}
        onCloseMobile={closeMobileNav}
      />
      {mobileNavOpen && (
        <button
          className="sidebar-overlay"
          type="button"
          aria-label="Close navigation"
          onClick={closeMobileNav}
        />
      )}
      <div className="app-main" inert={mobileNavOpen}>
        <Topbar
          onOpenPalette={() => setPaletteOpen(true)}
          navigationOpen={mobileNavOpen}
          onOpenNavigation={() => setMobileNavOpen((open) => !open)}
        />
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
