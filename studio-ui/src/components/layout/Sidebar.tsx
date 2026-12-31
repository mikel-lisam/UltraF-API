import { NavLink } from 'react-router-dom';

const links: { to: string; label: string; icon: string; end?: boolean }[] = [
  { to: '/', label: 'Dashboard', icon: '◆', end: true },
  { to: '/explorer', label: 'API Explorer', icon: '⌘' },
  { to: '/client', label: 'API Client', icon: '⇄' },
  { to: '/collections', label: 'Collections', icon: '☰' },
  { to: '/environments', label: 'Environments', icon: '⚙' },
  { to: '/tests', label: 'Test Center', icon: '✓' },
  { to: '/visual-builder', label: 'Visual Builder', icon: '▦' },
  { to: '/performance', label: 'Performance Lab', icon: '⏱' },
  { to: '/realtime', label: 'Realtime Lab', icon: '⚡' },
  { to: '/observatory', label: 'Observatory', icon: '◉' },
  { to: '/routes', label: 'Routes', icon: '↦' },
  { to: '/schemas', label: 'Schemas', icon: '{ }' },
  { to: '/runs', label: 'Runs', icon: '↻' },
  { to: '/reports', label: 'Reports', icon: '▤' },
  { to: '/websocket', label: 'WebSocket', icon: '∞' },
  { to: '/activity', label: 'Activity', icon: '≡' },
  { to: '/logs', label: 'Logs', icon: '≣' },
  { to: '/history', label: 'History', icon: '◷' },
  { to: '/settings', label: 'Settings', icon: '⚒' },
];

interface SidebarProps {
  onOpenPalette?: () => void;
  onToggleActivity?: () => void;
}

export function Sidebar({ onOpenPalette, onToggleActivity }: SidebarProps) {
  return (
    <aside className="sidebar" aria-label="Main navigation">
      <div className="brand">
        <span className="brand-mark">
          <img src="/logo-mark.png" alt="UltraF" />
        </span>
        <span className="brand-name">
          Ultra<span>F</span>
        </span>
      </div>
      <nav>
        <ul>
          {links.map((link) => (
            <li key={link.to}>
              <NavLink to={link.to} end={link.end}>
                <span className="nav-icon" aria-hidden>{link.icon}</span>
                {link.label}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <div className="sidebar-footer">
        <button className="ghost sm" type="button" style={{ width: '100%', justifyContent: 'flex-start' }} onClick={onOpenPalette}>
          ⌘ Command palette
        </button>
        {onToggleActivity && (
          <button className="ghost sm" type="button" style={{ width: '100%', justifyContent: 'flex-start' }} onClick={onToggleActivity}>
            ≡ Activity
          </button>
        )}
        <span style={{ marginTop: '0.4rem', display: 'block' }}>UltraF Studio · v0.1</span>
      </div>
    </aside>
  );
}
