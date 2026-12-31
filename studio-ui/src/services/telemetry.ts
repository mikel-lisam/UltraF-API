export interface TelemetryEvent { name: string; properties?: Record<string, string | number | boolean>; timestamp?: string; }

const queue: TelemetryEvent[] = [];

export function trackEvent(name: string, properties: TelemetryEvent['properties'] = {}): void {
  queue.push({ name, properties, timestamp: new Date().toISOString() });
  if (queue.length > 100) queue.shift();
}

export function getTelemetryEvents(): readonly TelemetryEvent[] { return queue; }
export function clearTelemetry(): void { queue.length = 0; }
