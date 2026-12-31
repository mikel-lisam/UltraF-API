export type WebSocketEvent = { type: string; data?: unknown };

export class StudioWebSocketClient {
  private socket?: WebSocket;
  private listeners = new Set<(event: WebSocketEvent) => void>();

  connect(url: string): void {
    this.close();
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    const target = url.startsWith('/') ? `${protocol}//${location.host}${url}` : url;
    this.socket = new WebSocket(target);
    this.socket.onmessage = (event) => {
      try { this.listeners.forEach((listener) => listener(JSON.parse(event.data) as WebSocketEvent)); }
      catch { this.listeners.forEach((listener) => listener({ type: 'message', data: event.data })); }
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

  close(): void { this.socket?.close(); this.socket = undefined; }
}

export const webSocketClient = new StudioWebSocketClient();
