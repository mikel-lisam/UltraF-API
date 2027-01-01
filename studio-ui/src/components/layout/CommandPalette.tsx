import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';

interface Command {
  id: string;
  label: string;
  hint?: string;
  section: string;
  run: () => void;
}

const NAV_COMMANDS: Command[] = [
  { id: 'nav-dashboard', label: 'Go to Dashboard', section: 'Navigation', run: () => {} },
  { id: 'nav-explorer', label: 'Go to API Explorer', section: 'Navigation', run: () => {} },
  { id: 'nav-client', label: 'Go to API Client', section: 'Navigation', run: () => {} },
  { id: 'nav-collections', label: 'Go to Collections', section: 'Navigation', run: () => {} },
  { id: 'nav-environments', label: 'Go to Environments', section: 'Navigation', run: () => {} },
  { id: 'nav-tests', label: 'Go to Test Center', section: 'Navigation', run: () => {} },
  { id: 'nav-performance', label: 'Go to Performance Lab', section: 'Navigation', run: () => {} },
  { id: 'nav-realtime', label: 'Go to Realtime Lab', section: 'Navigation', run: () => {} },
  { id: 'nav-observatory', label: 'Go to Observatory', section: 'Navigation', run: () => {} },
  { id: 'nav-routes', label: 'Go to Routes', section: 'Navigation', run: () => {} },
  { id: 'nav-schemas', label: 'Go to Schemas', section: 'Navigation', run: () => {} },
  { id: 'nav-runs', label: 'Go to Runs & Reports', section: 'Navigation', run: () => {} },
  { id: 'nav-activity', label: 'Go to Activity', section: 'Navigation', run: () => {} },
  { id: 'nav-logs', label: 'Go to Logs', section: 'Navigation', run: () => {} },
  { id: 'nav-settings', label: 'Go to Settings', section: 'Navigation', run: () => {} },
];

export function CommandPalette({ open, onClose }: { open: boolean; onClose: () => void }) {
  const [query, setQuery] = useState('');
  const [active, setActive] = useState(0);
  const navigate = useNavigate();
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) {
      setQuery('');
      setActive(0);
      requestAnimationFrame(() => inputRef.current?.focus());
    }
  }, [open]);

  const commands = useMemo(() => {
    const all = NAV_COMMANDS.map((command) => ({
      ...command,
      run: () => {
        if (command.id.startsWith('nav-')) {
          const route = command.id.replace('nav-', '').replace('-', '/');
          navigate(`/${route}`);
        }
        onClose();
      },
    }));
    if (!query.trim()) return all;
    return all.filter((command) =>
      command.label.toLowerCase().includes(query.toLowerCase()),
    );
  }, [query, navigate, onClose]);

  useEffect(() => {
    setActive(0);
  }, [query]);

  if (!open) return null;

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      setActive((index) => Math.min(index + 1, commands.length - 1));
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      setActive((index) => Math.max(index - 1, 0));
    } else if (event.key === 'Enter') {
      event.preventDefault();
      commands[active]?.run();
    } else if (event.key === 'Escape') {
      onClose();
    }
  };

  return (
    <div className="dialog-backdrop" onClick={onClose} role="presentation">
      <div
        className="command-palette"
        role="dialog"
        aria-modal="true"
        aria-label="Command palette"
        onClick={(event) => event.stopPropagation()}
      >
        <input
          ref={inputRef}
          className="command-palette-input"
          placeholder="Search commands and navigate…"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={handleKeyDown}
          aria-label="Command search"
        />
        <div className="command-palette-list">
          {commands.length === 0 ? (
            <div className="command-palette-empty">No commands found</div>
          ) : (
            commands.map((command, index) => (
              <button
                key={command.id}
                type="button"
                className={`command-palette-item ${index === active ? 'active' : ''}`}
                onMouseEnter={() => setActive(index)}
                onClick={command.run}
              >
                <span className="command-palette-label">{command.label}</span>
                <span className="command-palette-section">{command.section}</span>
              </button>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
