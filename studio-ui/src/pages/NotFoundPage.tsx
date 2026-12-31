import { Link } from 'react-router-dom';
import { EmptyState } from '../components/common/EmptyState';

export function NotFoundPage() {
  return <EmptyState title="Page not found" description="The requested Studio page does not exist." action={<Link className="primary" to="/">Return to dashboard</Link>} />;
}
