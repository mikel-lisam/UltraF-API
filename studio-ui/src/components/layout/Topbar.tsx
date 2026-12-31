import { useState } from 'react';
import { useTheme } from '../../hooks/useTheme';
import type { Theme } from '../../app/theme';

const THEMES: { value: Theme; label: string; icon: string }[] = [
  { value: 'light', label: 'Light', icon: '☀' },
  { value: 'dark', label: 'Dark', icon: '☾' },
  { value: 'system', label: 'Auto', icon: '◐' },
];

interface TopbarProps {
  onOpenPalette?: () => void;
}

export function Topbar({ onOpenPalette }: TopbarProps) {
  const { theme, setTheme } = useTheme();
  const [query, setQuery] = useState('');

  return (
    <header className="topbar">
      <div className="search">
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
        <span className="connection-status">
          <span className="connection-dot" /> Connected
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
              <span aria-hidden>{t.icon}</span>
            </button>
          ))}
        </div>
        {onOpenPalette && (
          <button className="ghost sm" type="button" onClick={onOpenPalette} aria-label="Command palette">
            ⌘K
          </button>
        )}
      </div>
    </header>
  );
}
