import { AppShell } from './components/layout/AppShell';
import { AppRouter } from './app/router';
import { useAuth } from './features/auth/auth-context';
import { LoginPage } from './pages/LoginPage';

export default function App() {
  const { authenticated, loading } = useAuth();
  if (loading) {
    return <div className="login-page"><div className="login-loading"><span className="spinner" /> Loading Studio…</div></div>;
  }
  if (!authenticated) {
    return <LoginPage />;
  }
  return <AppShell><AppRouter /></AppShell>;
}
