export interface StudioEvent { event?: string; data?: string; id?: string; }

export function parseEventStream(content: string): StudioEvent[] {
  const events: StudioEvent[] = [];
  let current: StudioEvent = {};
  for (const line of [...content.split(/\r?\n/), '']) {
    if (!line) { if (Object.keys(current).length) events.push(current); current = {}; continue; }
    if (line.startsWith(':')) continue;
    const [key, ...rest] = line.split(':');
    const value = rest.join(':').trimStart();
    if (key === 'event' || key === 'data' || key === 'id') current[key] = value;
  }
  return events;
}

export class StudioEventStream {
  private source?: EventSource;
  connect(url: string, onEvent: (event: StudioEvent) => void): void {
    this.source?.close();
    this.source = new EventSource(url);
    this.source.onmessage = (event) => onEvent({ data: event.data, id: event.lastEventId });
    this.source.addEventListener('studio', (event) => onEvent({ event: 'studio', data: (event as MessageEvent).data }));
  }
  close(): void { this.source?.close(); this.source = undefined; }
}
