import { Link } from 'react-router-dom';
import { useCollections } from '../hooks/useCollections';
import { useEnvironments } from '../hooks/useEnvironments';
import { useTests } from '../hooks/useTests';

export function DashboardPage() {
  const collections = useCollections();
  const environments = useEnvironments();
  const tests = useTests();
  return <div className="page"><header className="page-header"><h1>Dashboard</h1><p>Explore and test your UltraF APIs.</p></header><div className="card-grid"><Link className="card" to="/explorer"><h2>API explorer</h2><p>Send requests and inspect responses.</p></Link><Link className="card" to="/collections"><h2>Collections</h2><strong>{collections.collections.length}</strong><p>Saved request collections</p></Link><Link className="card" to="/environments"><h2>Environments</h2><strong>{environments.environments.length}</strong><p>Variables for each environment</p></Link><Link className="card" to="/tests"><h2>Tests</h2><strong>{tests.tests.length}</strong><p>Visual and generated tests</p></Link></div></div>;
}
