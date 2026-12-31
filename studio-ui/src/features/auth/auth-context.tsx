import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';
import { clearAuth, getAuth, isAuthenticated, login as loginRequest, logout as logoutRequest } from '../../services/auth-service';

interface AuthState {
  authenticated: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

export const AuthContext = createContext<AuthState>({
  authenticated: false,
  login: async () => undefined,
  logout: () => undefined,
});

export function AuthProvider({ children }: { children: ReactNode }) {
  const [authenticated, setAuthenticated] = useState<boolean>(() => isAuthenticated() || Boolean(getAuth()));

  const login = useCallback(async (username: string, password: string) => {
    await loginRequest(username, password);
    setAuthenticated(true);
  }, []);

  const logout = useCallback(() => {
    logoutRequest();
    setAuthenticated(false);
  }, []);

  const value = useMemo(() => ({ authenticated, login, logout }), [authenticated, login, logout]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  return useContext(AuthContext);
}

export function resetAuthState(): void {
  clearAuth();
}
