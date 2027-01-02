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
  { to: '/runs', label: 'Runs & Reports', icon: '↻' },
  { to: '/activity', label: 'Activity', icon: '≡' },
  { to: '/logs', label: 'Logs', icon: '≣' },
  { to: '/settings', label: 'Settings', icon: '⚒' },
];

interface SidebarProps {
  onOpenPalette?: () => void;
  onToggleActivity?: () => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
}

export function Sidebar({ onOpenPalette, onToggleActivity, collapsed, onToggleCollapse }: SidebarProps) {
  return (
    <aside className={`sidebar ${collapsed ? 'sidebar-collapsed' : ''}`} aria-label="Main navigation">
      <div className="brand">
        <span className="brand-mark">
          <img src={`${import.meta.env.BASE_URL}logo-mark.png`} alt="Studio" />
        </span>
        {!collapsed && (
          <button
            className="collapse-btn"
            type="button"
            onClick={onToggleCollapse}
            aria-label="Collapse sidebar"
            title="Collapse sidebar"
          >
            ⟨
          </button>
        )}
        {collapsed && (
          <button
            className="collapse-btn"
            type="button"
            onClick={onToggleCollapse}
            aria-label="Expand sidebar"
            title="Expand sidebar"
          >
            ⟩
          </button>
        )}
      </div>
      <nav>
        <ul>
          {links.map((link) => (
            <li key={link.to}>
              <NavLink to={link.to} end={link.end} title={link.label}>
                <span className="nav-icon" aria-hidden>{link.icon}</span>
                {!collapsed && <span className="nav-label">{link.label}</span>}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      {!collapsed && (
        <div className="sidebar-footer">
          <button className="ghost sm" type="button" style={{ width: '100%', justifyContent: 'flex-start' }} onClick={onOpenPalette}>
            ⌘ Command palette
          </button>
          {onToggleActivity && (
            <button className="ghost sm" type="button" style={{ width: '100%', justifyContent: 'flex-start' }} onClick={onToggleActivity}>
              ≡ Activity
            </button>
          )}
          <span className="studio-tag">Studio · v0.1</span>
        </div>
      )}
    </aside>
  );
}
