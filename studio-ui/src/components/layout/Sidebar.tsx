import { NavLink } from 'react-router-dom';

const links = [
  ['/', 'Dashboard'], ['/explorer', 'Explorer'], ['/collections', 'Collections'],
  ['/environments', 'Environments'], ['/tests', 'Tests'], ['/visual-builder', 'Visual builder'],
  ['/runs', 'Runs'], ['/reports', 'Reports'], ['/websocket', 'WebSocket'], ['/schemas', 'Schemas'],
  ['/activity', 'Activity'], ['/logs', 'Logs'], ['/settings', 'Settings'],
] as const;

export function Sidebar() {
  return <nav className="sidebar" aria-label="Main navigation"><div className="brand"><img src="/ultra-f-api.png" alt="ULTRA-F API" /><span>Studio</span></div><ul>{links.map(([to, label]) => <li key={to}><NavLink to={to} end={to === '/'}>{label}</NavLink></li>)}</ul></nav>;
}
