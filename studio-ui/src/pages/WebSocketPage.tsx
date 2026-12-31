import { useEffect, useState } from 'react';
import { webSocketClient } from '../services/websocket-client';
import { CodeEditor } from '../components/common/CodeEditor';

export function WebSocketPage() {
  const [url, setUrl] = useState('/ws');
  const [messages, setMessages] = useState<string[]>([]);
  const [draft, setDraft] = useState('{"type":"ping"}');
  useEffect(() => webSocketClient.onEvent((event) => setMessages((items) => [...items, JSON.stringify(event)])), []);
  const connect = () => { try { webSocketClient.connect(url); } catch (error) { setMessages((items) => [...items, String(error)]); } };
  return <div className="page"><header className="page-header"><h1>WebSocket</h1><p>Connect to a WebSocket endpoint and inspect events.</p></header><label>URL <input value={url} onChange={(event) => setUrl(event.target.value)} /></label><button className="primary" onClick={connect}>Connect</button><CodeEditor label="Message" value={draft} onChange={setDraft} /><button onClick={() => { try { webSocketClient.send(draft); } catch (error) { setMessages((items) => [...items, String(error)]); } }}>Send</button><ul>{messages.map((message, index) => <li key={index}><code>{message}</code></li>)}</ul></div>;
}
