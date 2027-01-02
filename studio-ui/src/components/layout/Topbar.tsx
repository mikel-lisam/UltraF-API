import { useEffect, useState } from 'react';
import { Command, LogOut, Menu, Monitor, Moon, Search, Sun, type LucideIcon } from 'lucide-react';
import { useTheme } from '../../hooks/useTheme';
import { useAuth } from '../../features/auth/auth-context';
import type { Theme } from '../../app/theme';

const THEMES: { value: Theme; label: string; Icon: LucideIcon }[] = [
  { value: 'light', label: 'Light', Icon: Sun },
  { value: 'dark', label: 'Dark', Icon: Moon },
  { value: 'system', label: 'Auto', Icon: Monitor },
];

interface TopbarProps {
  onOpenPalette?: () => void;
  navigationOpen?: boolean;
  onOpenNavigation?: () => void;
}

type ConnectionState = 'checking' | 'connected' | 'offline';

export function Topbar({ onOpenPalette, navigationOpen = false, onOpenNavigation }: TopbarProps) {
  const { theme, setTheme } = useTheme();
  const { authenticationRequired, logout } = useAuth();
  const [query, setQuery] = useState('');
  const [connection, setConnection] = useState<ConnectionState>('checking');

  // The status is probed from the backend health endpoint (and re-checked
  // periodically) rather than assumed, so a dead server shows Offline.
  useEffect(() => {
    let active = true;
    const check = async () => {
      try {
        const response = await fetch('/studio/health');
        if (active) setConnection(response.ok ? 'connected' : 'offline');
      } catch {
        if (active) setConnection('offline');
      }
    };
    void check();
    const timer = window.setInterval(check, 30_000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, []);

  const dotStyle =
    connection === 'connected'
      ? undefined
      : { background: connection === 'offline' ? 'var(--color-danger)' : 'var(--color-muted)' };

  return (
    <header className="topbar">
      {onOpenNavigation && (
        <button
          className="mobile-nav-btn ghost sm"
          type="button"
          onClick={onOpenNavigation}
          aria-label={navigationOpen ? 'Close navigation' : 'Open navigation'}
          aria-expanded={navigationOpen}
          aria-controls="studio-sidebar"
          title={navigationOpen ? 'Close navigation' : 'Open navigation'}
        >
          <Menu size={20} aria-hidden />
        </button>
      )}
      <div className="search">
        <Search className="search-icon" size={16} aria-hidden />
        <input
          aria-label="Global search"
          placeholder="Search routes, collections, tests…"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onFocus={onOpenPalette}
          onClick={onOpenPalette}
        />
      </div>
      <div className="topbar-right">
        <span
          className="connection-status"
          title="Studio backend health (polled every 30 seconds)"
        >
          <span className="connection-dot" style={dotStyle} />
          <span className="connection-label">
            {connection === 'connected' ? 'Connected' : connection === 'offline' ? 'Offline' : 'Checking…'}
          </span>
        </span>
        <div className="theme-pill" role="group" aria-label="Theme">
          {THEMES.map((t) => (
            <button
              key={t.value}
              type="button"
              className={theme === t.value ? 'active' : ''}
              aria-label={t.label}
              onClick={() => setTheme(t.value)}
            >
              <t.Icon size={15} aria-hidden />
            </button>
          ))}
        </div>
        {onOpenPalette && (
          <button className="ghost sm" type="button" onClick={onOpenPalette} aria-label="Command palette">
            <Command size={15} />
            <span className="topbar-action-label">⌘K</span>
          </button>
        )}
        {authenticationRequired && (
          <button className="ghost sm" type="button" onClick={logout}>
            <LogOut size={15} />
            <span className="topbar-action-label">Log out</span>
          </button>
        )}
      </div>
    </header>
  );
}
