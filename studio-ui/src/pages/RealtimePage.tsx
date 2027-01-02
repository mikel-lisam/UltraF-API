import { useEffect, useRef, useState } from 'react';
import { webSocketClient, type WebSocketEvent } from '../services/websocket-client';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';
import { StatusBadge } from '../components/common/StatusBadge';

interface RealtimeMessage {
  direction: 'sent' | 'received' | 'system';
  timestamp: string;
  content: string;
}

export function RealtimePage() {
  const [url, setUrl] = useState('/ws');
  const [connected, setConnected] = useState(false);
  const [connecting, setConnecting] = useState(false);
  const [messages, setMessages] = useState<RealtimeMessage[]>([]);
  const [draft, setDraft] = useState('{"type":"ping"}');
  const [error, setError] = useState<string | null>(null);
  const urlRef = useRef(url);
  urlRef.current = url;

  const push = (direction: RealtimeMessage['direction'], content: string) => {
    setMessages((items) => [
      ...items.slice(-200),
      { direction, timestamp: new Date().toLocaleTimeString(), content },
    ]);
  };

  // Connection state follows the socket lifecycle events — 'Connected' is
  // shown only after the handshake actually succeeds, never optimistically.
  useEffect(() => {
    const handler = (event: WebSocketEvent) => {
      if (event.type === 'open') {
        setConnecting(false);
        setConnected(true);
        setError(null);
        push('system', `Connected to ${urlRef.current}`);
      } else if (event.type === 'close') {
        setConnecting(false);
        setConnected(false);
        push('system', `Connection closed (code ${event.code ?? '?'})`);
      } else if (event.type === 'error') {
        setConnecting(false);
        setError(event.message ?? 'WebSocket connection failed');
      } else {
        push('received', JSON.stringify(event.data ?? event));
      }
    };
    return webSocketClient.onEvent(handler);
  }, []);

  const connect = () => {
    setError(null);
    setConnecting(true);
    push('system', `Connecting to ${url}…`);
    try {
      webSocketClient.connect(url);
    } catch (cause) {
      setConnecting(false);
      setError(cause instanceof Error ? cause.message : 'Connection failed');
    }
  };

  const disconnect = () => {
    webSocketClient.close();
    setConnecting(false);
    setConnected(false);
  };

  const send = () => {
    if (!connected) return;
    try {
      webSocketClient.send(draft);
      push('sent', draft);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Send failed');
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <div className="page-header-row">
          <div>
            <h1>Realtime Lab</h1>
            <p>Test WebSocket connections, inspect messages, and monitor connection lifecycle.</p>
          </div>
          <div className="row" style={{ gap: '0.5rem' }}>
            <StatusBadge status={connected ? 'success' : connecting ? 'info' : 'warning'} />
            <span className="text-sm muted">
              {connected ? 'Connected' : connecting ? 'Connecting…' : 'Disconnected'}
            </span>
          </div>
        </div>
      </header>

      <div className="editor-layout">
        <div className="panel">
          <div className="panel-header"><h2>Connection</h2></div>
          <div className="panel-body col" style={{ gap: '0.9rem' }}>
            <label>
              WebSocket URL
              <input value={url} onChange={(event) => setUrl(event.target.value)} placeholder="/ws" />
            </label>
            <div className="row">
              {!connected ? (
                <button className="primary" type="button" onClick={connect} disabled={connecting}>
                  {connecting ? 'Connecting…' : 'Connect'}
                </button>
              ) : (
                <button className="danger" type="button" onClick={disconnect}>Disconnect</button>
              )}
            </div>
            {error && <ErrorState error={error} />}
            <label>
              Message
              <textarea value={draft} onChange={(event) => setDraft(event.target.value)} rows={4} />
            </label>
            <button className="primary" type="button" onClick={send} disabled={!connected}>Send message</button>
          </div>
        </div>
        <div className="panel">
          <div className="panel-header">
            <h2>Messages</h2>
            <span className="muted text-sm">{messages.length} messages</span>
          </div>
          <div className="panel-body" style={{ maxHeight: '32rem', overflowY: 'auto' }}>
            {messages.length === 0 ? (
              <EmptyState title="No messages" description="Connect and send messages to see them here." />
            ) : (
              messages.map((message, index) => (
                <div key={index} className="activity-event" style={{ borderBottom: '1px solid var(--color-border)' }}>
                  <span className="text-mono text-sm" style={{ overflowWrap: 'anywhere' }}>{message.content}</span>
                  <span className="row" style={{ gap: '0.4rem' }}>
                    <StatusBadge status={message.direction === 'sent' ? 'info' : message.direction === 'system' ? 'warning' : 'success'} />
                    <span className="muted text-sm">{message.timestamp}</span>
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
