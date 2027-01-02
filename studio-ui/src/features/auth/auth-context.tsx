import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { apiClient } from '../../services/api-client';
import { clearAuth, getAuth, isAuthenticated, login as loginRequest, logout as logoutRequest } from '../../services/auth-service';

interface AuthState {
  authenticated: boolean;
  /** Whether the backend enforces authentication (drives the Log out button). */
  authenticationRequired: boolean;
  /** True while the backend settings are still being checked. */
  loading: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

export const AuthContext = createContext<AuthState>({
  authenticated: false,
  authenticationRequired: false,
  loading: true,
  login: async () => undefined,
  logout: () => undefined,
});

interface StudioSettings {
  authentication_required?: boolean;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [authenticationRequired, setAuthenticationRequired] = useState<boolean | null>(null);

  // Ask the backend whether authentication is enforced.  When it is not,
  // the Studio is open and no login is needed; when it is, fall back to the
  // stored token so returning users skip the login screen.
  useEffect(() => {
    let active = true;
    apiClient
      .get<StudioSettings>('/settings')
      .then((settings) => {
        if (!active) return;
        setAuthenticationRequired(Boolean(settings.authentication_required));
      })
      .catch(() => {
        // If the settings call fails, assume authentication is required so
        // the login screen stays visible rather than leaking access.
        if (active) setAuthenticationRequired(true);
      });
    return () => {
      active = false;
    };
  }, []);

  const authenticated = authenticationRequired === false || (authenticationRequired === true && (isAuthenticated() || Boolean(getAuth())));

  const login = useCallback(async (username: string, password: string) => {
    await loginRequest(username, password);
    setAuthenticationRequired(true);
  }, []);

  const logout = useCallback(() => {
    logoutRequest();
    setAuthenticationRequired(true);
  }, []);

  const value = useMemo(
    () => ({ authenticated, authenticationRequired: authenticationRequired === true, loading: authenticationRequired === null, login, logout }),
    [authenticated, authenticationRequired, login, logout],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  return useContext(AuthContext);
}

export function resetAuthState(): void {
  clearAuth();
}
