import { NavLink } from 'react-router-dom';
import {
  Activity,
  Braces,
  ChevronsLeft,
  ChevronsRight,
  Command,
  Compass,
  FlaskConical,
  Gauge,
  Globe,
  History,
  Layers,
  LayoutDashboard,
  ListChecks,
  Radio,
  Route,
  ScrollText,
  Send,
  Settings,
  Workflow,
  type LucideIcon,
} from 'lucide-react';

interface NavItem {
  to: string;
  label: string;
  icon: LucideIcon;
  end?: boolean;
}

interface NavSection {
  title: string;
  items: NavItem[];
}

const NAV: NavSection[] = [
  {
    title: 'Overview',
    items: [{ to: '/', label: 'Dashboard', icon: LayoutDashboard, end: true }],
  },
  {
    title: 'Build',
    items: [
      { to: '/explorer', label: 'API Explorer', icon: Compass },
      { to: '/client', label: 'API Client', icon: Send },
      { to: '/collections', label: 'Collections', icon: Layers },
      { to: '/environments', label: 'Environments', icon: Globe },
    ],
  },
  {
    title: 'Test',
    items: [
      { to: '/tests', label: 'Test Center', icon: FlaskConical },
      { to: '/visual-builder', label: 'Visual Builder', icon: Workflow },
      { to: '/runs', label: 'Runs & Reports', icon: History },
    ],
  },
  {
    title: 'Operate',
    items: [
      { to: '/performance', label: 'Performance Lab', icon: Gauge },
      { to: '/realtime', label: 'Realtime Lab', icon: Radio },
      { to: '/observatory', label: 'Observatory', icon: Activity },
      { to: '/routes', label: 'Routes', icon: Route },
      { to: '/schemas', label: 'Schemas', icon: Braces },
      { to: '/activity', label: 'Activity', icon: ListChecks },
      { to: '/logs', label: 'Logs', icon: ScrollText },
      { to: '/settings', label: 'Settings', icon: Settings },
    ],
  },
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
        <img className="brand-logo" src={`${import.meta.env.BASE_URL}logo-emblem.png`} alt="UltraF" />
        {!collapsed && (
          <span className="brand-word">
            UltraF<span className="brand-word-sub">Studio</span>
          </span>
        )}
        <button
          className="collapse-btn"
          type="button"
          onClick={onToggleCollapse}
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? <ChevronsRight size={16} /> : <ChevronsLeft size={16} />}
        </button>
      </div>
      <nav>
        {NAV.map((section) => (
          <div className="nav-section" key={section.title}>
            {!collapsed && <div className="nav-section-title">{section.title}</div>}
            <ul>
              {section.items.map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.to}>
                    <NavLink to={item.to} end={item.end} title={item.label}>
                      <Icon className="nav-icon" size={18} strokeWidth={2} />
                      {!collapsed && <span className="nav-label">{item.label}</span>}
                    </NavLink>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>
      <div className="sidebar-footer">
        <button className="footer-btn" type="button" onClick={onOpenPalette} title="Command palette (Ctrl/⌘+K)">
          <Command size={16} />
          {!collapsed && (
            <>
              <span>Command palette</span>
              <kbd>⌘K</kbd>
            </>
          )}
        </button>
        {onToggleActivity && (
          <button className="footer-btn" type="button" onClick={onToggleActivity} title="Activity panel (Ctrl/⌘+J)">
            <Activity size={16} />
            {!collapsed && (
              <>
                <span>Activity</span>
                <kbd>⌘J</kbd>
              </>
            )}
          </button>
        )}
        {!collapsed && <span className="studio-tag">UltraF Studio · v0.1</span>}
      </div>
    </aside>
  );
}
