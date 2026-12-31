import { useState } from 'react';
import { useTheme } from '../../hooks/useTheme';

export function Topbar() {
  const { theme, setTheme } = useTheme();
  const [query, setQuery] = useState('');
  return <header className="topbar"><input aria-label="Global search" placeholder="Search Studio…" value={query} onChange={(event) => setQuery(event.target.value)} /><label>Theme <select aria-label="Theme" value={theme} onChange={(event) => setTheme(event.target.value as 'light' | 'dark' | 'system')}><option value="light">Light</option><option value="dark">Dark</option><option value="system">System</option></select></label></header>;
}
