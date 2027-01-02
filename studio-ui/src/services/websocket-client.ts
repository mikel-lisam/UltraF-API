export type WebSocketEvent = {
  /** 'open' | 'close' | 'error' for lifecycle events; 'message' or the
   *  parsed payload's own `type` for data events. */
  type: string;
  data?: unknown;
  code?: number;
  reason?: string;
  message?: string;
};

export class StudioWebSocketClient {
  private socket?: WebSocket;
  private listeners = new Set<(event: WebSocketEvent) => void>();

  get connected(): boolean {
    return this.socket?.readyState === WebSocket.OPEN;
  }

  connect(url: string): void {
    this.close();
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    const target = url.startsWith('/') ? `${protocol}//${location.host}${url}` : url;
    const socket = new WebSocket(target);
    this.socket = socket;
    // Lifecycle must be surfaced honestly: a refused connection fires
    // 'error' then 'close', never 'open'.
    socket.onopen = () => this.emit({ type: 'open' });
    socket.onerror = () => this.emit({ type: 'error', message: 'WebSocket connection failed' });
    socket.onclose = (event) => this.emit({ type: 'close', code: event.code, reason: event.reason });
    socket.onmessage = (event) => {
      try {
        this.emit(JSON.parse(event.data) as WebSocketEvent);
      } catch {
        this.emit({ type: 'message', data: event.data });
      }
    };
  }

  onEvent(listener: (event: WebSocketEvent) => void): () => void {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  send(data: unknown): void {
    if (this.socket?.readyState !== WebSocket.OPEN) throw new Error('WebSocket is not connected');
    this.socket.send(typeof data === 'string' ? data : JSON.stringify(data));
  }

  close(): void {
    this.socket?.close();
    this.socket = undefined;
  }

  private emit(event: WebSocketEvent): void {
    this.listeners.forEach((listener) => listener(event));
  }
}

export const webSocketClient = new StudioWebSocketClient();
