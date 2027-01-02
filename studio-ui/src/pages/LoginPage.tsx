import { useState, type FormEvent } from 'react';
import { useAuth } from '../features/auth/auth-context';

export function LoginPage() {
  const { login } = useAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await login(username, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={onSubmit}>
        <div className="row" style={{ justifyContent: 'center', marginBottom: '0.5rem' }}>
          <span className="brand-mark" style={{ width: '4rem', height: '4rem' }}>
            <img src={`${import.meta.env.BASE_URL}logo-mark.png`} alt="Studio" style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
          </span>
        </div>
        <div style={{ textAlign: 'center' }}>
          <h1>Studio</h1>
          <p className="login-subtitle">Sign in to manage collections, environments, and tests.</p>
        </div>
        {error ? <p className="login-error">{error}</p> : null}
        <label>
          Username
          <input
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            autoComplete="username"
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete="current-password"
            required
          />
        </label>
        <button type="submit" className="primary lg" disabled={submitting}>
          {submitting ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
    </div>
  );
}
