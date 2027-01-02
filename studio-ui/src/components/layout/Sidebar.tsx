import { useEffect, useState } from 'react';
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
  X,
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

const MOBILE_NAV_QUERY = '(max-width: 768px)';

interface SidebarProps {
  onOpenPalette?: () => void;
  onToggleActivity?: () => void;
  collapsed: boolean;
  onToggleCollapse: () => void;
  /** Controls the off-canvas drawer below 768px; desktop layouts ignore it. */
  mobileOpen?: boolean;
  onNavigate?: () => void;
  onCloseMobile?: () => void;
}

export function Sidebar({
  onOpenPalette,
  onToggleActivity,
  collapsed,
  onToggleCollapse,
  mobileOpen = false,
  onNavigate,
  onCloseMobile,
}: SidebarProps) {
  const [isMobileViewport, setIsMobileViewport] = useState(false);

  // Keep a closed mobile drawer out of the tab order and accessibility tree.
  // CSS alone would leave its links focusable while translated off-screen.
  useEffect(() => {
    const query = window.matchMedia?.(MOBILE_NAV_QUERY);
    if (!query) return;

    const sync = () => setIsMobileViewport(query.matches);
    sync();
    query.addEventListener('change', sync);
    return () => query.removeEventListener('change', sync);
  }, []);

  // The mobile drawer always presents the expanded navigation, even if the
  // desktop sidebar was collapsed before the viewport shrank (or while the
  // drawer is sliding closed).
  const effectiveCollapsed = collapsed && !isMobileViewport;

  const className = [
    'sidebar',
    effectiveCollapsed ? 'sidebar-collapsed' : '',
    mobileOpen ? 'sidebar-mobile-open' : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <aside
      id="studio-sidebar"
      className={className}
      aria-label="Main navigation"
      inert={isMobileViewport && !mobileOpen}
    >
      <div className="brand">
        <img className="brand-logo" src={`${import.meta.env.BASE_URL}logo-emblem.png`} alt="UltraF" />
        {!effectiveCollapsed && (
          <span className="brand-word">
            UltraF<span className="brand-word-sub">Studio</span>
          </span>
        )}
        <button
          className="collapse-btn desktop-collapse-btn"
          type="button"
          onClick={onToggleCollapse}
          aria-label={effectiveCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          title={effectiveCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {effectiveCollapsed ? <ChevronsRight size={16} /> : <ChevronsLeft size={16} />}
        </button>
        {onCloseMobile && (
          <button
            className="collapse-btn mobile-close-btn"
            type="button"
            onClick={onCloseMobile}
            aria-label="Close navigation"
            title="Close navigation"
          >
            <X size={16} />
          </button>
        )}
      </div>
      <nav>
        {NAV.map((section) => (
          <div className="nav-section" key={section.title}>
            {!effectiveCollapsed && <div className="nav-section-title">{section.title}</div>}
            <ul>
              {section.items.map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.to}>
                    <NavLink to={item.to} end={item.end} title={item.label} onClick={onNavigate}>
                      <Icon className="nav-icon" size={18} strokeWidth={2} />
                      {!effectiveCollapsed && <span className="nav-label">{item.label}</span>}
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
          {!effectiveCollapsed && (
            <>
              <span>Command palette</span>
              <kbd>⌘K</kbd>
            </>
          )}
        </button>
        {onToggleActivity && (
          <button className="footer-btn" type="button" onClick={onToggleActivity} title="Activity panel (Ctrl/⌘+J)">
            <Activity size={16} />
            {!effectiveCollapsed && (
              <>
                <span>Activity</span>
                <kbd>⌘J</kbd>
              </>
            )}
          </button>
        )}
        {!effectiveCollapsed && <span className="studio-tag">UltraF Studio · v0.1</span>}
      </div>
    </aside>
  );
}
