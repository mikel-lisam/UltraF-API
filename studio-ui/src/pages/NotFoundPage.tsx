import { Link } from 'react-router-dom';
import { EmptyState } from '../components/common/EmptyState';

export function NotFoundPage() {
  return (
    <div className="page">
      <EmptyState
        title="Page not found"
        description="The requested Studio page does not exist."
        action={<Link className="btn primary" to="/">Return to dashboard</Link>}
      />
    </div>
  );
}
