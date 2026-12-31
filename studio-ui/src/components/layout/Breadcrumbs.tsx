import { Link, useLocation } from 'react-router-dom';

export function Breadcrumbs() {
  const { pathname } = useLocation();
  const parts = pathname.split('/').filter(Boolean);
  return (
    <nav aria-label="Breadcrumb" className="breadcrumbs">
      <Link to="/">Home</Link>
      {parts.map((part, index) => (
        <span key={part} className="row" style={{ gap: '0.4rem' }}>
          <span className="crumb-sep" aria-hidden>/</span>
          <Link to={`/${parts.slice(0, index + 1).join('/')}`}>
            {part.replaceAll('-', ' ')}
          </Link>
        </span>
      ))}
    </nav>
  );
}
