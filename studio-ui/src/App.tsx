import { AppShell } from './components/layout/AppShell';
import { AppRouter } from './app/router';
import { useAuth } from './features/auth/auth-context';
import { LoginPage } from './pages/LoginPage';

export default function App() {
  const { authenticated } = useAuth();
  if (!authenticated) {
    return <LoginPage />;
  }
  return <AppShell><AppRouter /></AppShell>;
}
