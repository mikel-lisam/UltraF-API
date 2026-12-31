export function RequestActions({ onSend, onSave, sending = false }: { onSend?: () => void; onSave?: () => void; sending?: boolean }) {
  return <div className="request-actions">{onSave && <button type="button" onClick={onSave}>Save</button>}{onSend && <button type="button" className="primary" disabled={sending} onClick={onSend}>{sending ? 'Sending…' : 'Send'}</button>}</div>;
}
