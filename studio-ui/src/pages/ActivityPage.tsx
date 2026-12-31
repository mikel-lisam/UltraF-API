import { useEffect, useState } from 'react';
import { getActivity } from '../features/activity/activity-api';
import type { ActivityEvent } from '../features/activity/activity-types';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { formatDate } from '../utils/format';

export function ActivityPage() {
  const [events, setEvents] = useState<ActivityEvent[]>([]);
  const [error, setError] = useState<unknown>(null);
  useEffect(() => { getActivity().then(setEvents).catch(setError); }, []);
  return <div className="page"><header className="page-header"><h1>Activity</h1><p>Studio execution and administration events.</p></header>{error ? <ErrorState error={error} /> : events.length ? <ul className="resource-list">{events.map((event, index) => <li key={event.id ?? index}><strong>{event.action}</strong><span>{event.actor ?? 'system'}</span><time>{formatDate(event.created_at)}</time></li>)}</ul> : <EmptyState title="No activity" description="Activity will appear after you use Studio." />}</div>;
}
