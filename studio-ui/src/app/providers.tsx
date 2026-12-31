import { createContext, useMemo, useState, type ReactNode } from 'react';
import { QueryClient, queryClient } from './query-client';
import { defaultPermissions } from './permissions';
import { AuthProvider } from '../features/auth/auth-context';
import { ActivityProvider } from '../features/activity/activity-context';
import type { Theme } from './theme';
import type { Permission } from '../types/studio';

export const ThemeContext = createContext<{ theme: Theme; setTheme: (theme: Theme) => void }>({ theme: 'system', setTheme: () => undefined });
export const PermissionContext = createContext<{ permissions: Permission[]; setPermissions: (permissions: Permission[]) => void }>({ permissions: defaultPermissions, setPermissions: () => undefined });
export const QueryClientContext = createContext<QueryClient>(queryClient);

export function Providers({ children }: { children: ReactNode }) {
  const [theme, setTheme] = useState<Theme>('system');
  const [permissions, setPermissions] = useState<Permission[]>(defaultPermissions);
  const [client] = useState(() => new QueryClient());
  const themeValue = useMemo(() => ({ theme, setTheme }), [theme]);
  const permissionValue = useMemo(() => ({ permissions, setPermissions }), [permissions]);
  return (
    <ThemeContext.Provider value={themeValue}>
      <PermissionContext.Provider value={permissionValue}>
        <AuthProvider>
          <ActivityProvider>
            <QueryClientContext.Provider value={client}>{children}</QueryClientContext.Provider>
          </ActivityProvider>
        </AuthProvider>
      </PermissionContext.Provider>
    </ThemeContext.Provider>
  );
}
