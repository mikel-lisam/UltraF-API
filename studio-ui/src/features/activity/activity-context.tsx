import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';
import type { ActivityEvent, LogEntry } from './activity-types';

interface ActivityState {
  events: ActivityEvent[];
  logs: LogEntry[];
  logFilter: string;
  setLogFilter: (value: string) => void;
  refresh: () => Promise<void>;
}

const ActivityContext = createContext<ActivityState>({
  events: [],
  logs: [],
  logFilter: '',
  setLogFilter: () => undefined,
  refresh: async () => undefined,
});

export function ActivityProvider({ children }: { children: ReactNode }) {
  const [events, setEvents] = useState<ActivityEvent[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [logFilter, setLogFilter] = useState('');

  const refresh = useCallback(async () => {
    const [history, logEntries] = await Promise.allSettled([
      import('./activity-api').then((mod) => mod.getActivity(50)),
      import('./activity-api').then((mod) => mod.getLogs()),
    ]);
    if (history.status === 'fulfilled') setEvents(history.value);
    if (logEntries.status === 'fulfilled') setLogs(logEntries.value);
  }, []);

  const value = useMemo(
    () => ({ events, logs, logFilter, setLogFilter, refresh }),
    [events, logs, logFilter, refresh],
  );
  return <ActivityContext.Provider value={value}>{children}</ActivityContext.Provider>;
}

export function useActivity(): ActivityState {
  return useContext(ActivityContext);
}
