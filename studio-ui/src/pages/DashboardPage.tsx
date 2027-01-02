import { Link } from 'react-router-dom';
import {
  Activity, Compass, FlaskConical, Gauge, Globe, Layers, Radio, Send,
  type LucideIcon,
} from 'lucide-react';
import { useCollections } from '../hooks/useCollections';
import { useEnvironments } from '../hooks/useEnvironments';
import { useTests } from '../hooks/useTests';
import { useRoutes } from '../hooks/useRoutes';

export function DashboardPage() {
  const collections = useCollections();
  const environments = useEnvironments();
  const tests = useTests();
  const routes = useRoutes();

  const quickLinks: { to: string; title: string; Icon: LucideIcon; desc: string }[] = [
    { to: '/explorer', title: 'API Explorer', Icon: Compass, desc: 'Discover endpoints, inspect schemas, and explore your API surface.' },
    { to: '/client', title: 'API Client', Icon: Send, desc: 'Build and send requests with native or browser execution.' },
    { to: '/collections', title: 'Collections', Icon: Layers, desc: 'Organize requests into reusable, shareable collections.' },
    { to: '/environments', title: 'Environments', Icon: Globe, desc: 'Manage variables and secrets for local, dev, staging, and prod.' },
    { to: '/tests', title: 'Test Center', Icon: FlaskConical, desc: 'Build visual tests, run them, and inspect results.' },
    { to: '/performance', title: 'Performance Lab', Icon: Gauge, desc: 'Run load tests and measure latency, throughput, and errors.' },
    { to: '/realtime', title: 'Realtime Lab', Icon: Radio, desc: 'Test WebSocket connections and inspect live messages.' },
    { to: '/observatory', title: 'Observatory', Icon: Activity, desc: 'Inspect logs, events, and request diagnostics.' },
  ];

  return (
    <div className="page">
      <header className="page-header">
        <div className="page-header-row">
          <div>
            <h1>Dashboard</h1>
            <p>A unified workspace for exploring, testing, and managing your APIs.</p>
          </div>
          <Link to="/client" className="btn primary">New request</Link>
        </div>
      </header>

      <div className="stat-grid" style={{ marginBottom: '1.5rem' }}>
        <div className="stat-tile">
          <div className="stat-value">{collections.collections.length}</div>
          <div className="stat-label">Collections</div>
        </div>
        <div className="stat-tile">
          <div className="stat-value">{environments.environments.length}</div>
          <div className="stat-label">Environments</div>
        </div>
        <div className="stat-tile">
          <div className="stat-value">{tests.tests.length}</div>
          <div className="stat-label">Tests</div>
        </div>
        <div className="stat-tile">
          <div className="stat-value">{routes.routes.length}</div>
          <div className="stat-label">Routes</div>
        </div>
      </div>

      <h2 className="text-sm muted" style={{ textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: '0.75rem' }}>Studio</h2>
      <div className="card-grid">
        {quickLinks.map((link) => (
          <Link key={link.to} className="card" to={link.to}>
            <span className="quick-icon" aria-hidden>
              <link.Icon size={20} />
            </span>
            <h3 style={{ margin: '0.7rem 0 0.3rem' }}>{link.title}</h3>
            <p className="muted" style={{ margin: 0 }}>{link.desc}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}
