import { useEffect, useRef, useState } from 'react';
import { webSocketClient } from '../services/websocket-client';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';
import { StatusBadge } from '../components/common/StatusBadge';

interface RealtimeMessage {
  direction: 'sent' | 'received';
  timestamp: string;
  content: string;
}

export function RealtimePage() {
  const [url, setUrl] = useState('/ws');
  const [connected, setConnected] = useState(false);
  const [messages, setMessages] = useState<RealtimeMessage[]>([]);
  const [draft, setDraft] = useState('{"type":"ping"}');
  const [error, setError] = useState<string | null>(null);
  const connectedRef = useRef(false);

  useEffect(() => {
    const handler = (event: unknown) => {
      setMessages((items) => [
        ...items.slice(-200),
        { direction: 'received', timestamp: new Date().toLocaleTimeString(), content: JSON.stringify(event) },
      ]);
    };
    return webSocketClient.onEvent(handler);
  }, []);

  const connect = () => {
    setError(null);
    try {
      webSocketClient.connect(url);
      setConnected(true);
      connectedRef.current = true;
      setMessages((items) => [
        ...items,
        { direction: 'sent', timestamp: new Date().toLocaleTimeString(), content: `Connected to ${url}` },
      ]);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Connection failed');
      setConnected(false);
    }
  };

  const disconnect = () => {
    webSocketClient.close();
    setConnected(false);
    connectedRef.current = false;
  };

  const send = () => {
    if (!connected) return;
    try {
      webSocketClient.send(draft);
      setMessages((items) => [
        ...items.slice(-200),
        { direction: 'sent', timestamp: new Date().toLocaleTimeString(), content: draft },
      ]);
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
            <StatusBadge status={connected ? 'success' : 'warning'} />
            <span className="text-sm muted">{connected ? 'Connected' : 'Disconnected'}</span>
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
                <button className="primary" type="button" onClick={connect}>Connect</button>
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
                    <StatusBadge status={message.direction === 'sent' ? 'info' : 'success'} />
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
