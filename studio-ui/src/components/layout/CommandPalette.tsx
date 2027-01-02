import { useEffect, useMemo, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';

interface Command {
  id: string;
  label: string;
  hint?: string;
  section: string;
  run: () => void;
}

const NAV_COMMANDS: { id: string; label: string; to: string }[] = [
  { id: 'nav-dashboard', label: 'Go to Dashboard', to: '/' },
  { id: 'nav-explorer', label: 'Go to API Explorer', to: '/explorer' },
  { id: 'nav-client', label: 'Go to API Client', to: '/client' },
  { id: 'nav-collections', label: 'Go to Collections', to: '/collections' },
  { id: 'nav-environments', label: 'Go to Environments', to: '/environments' },
  { id: 'nav-tests', label: 'Go to Test Center', to: '/tests' },
  { id: 'nav-visual-builder', label: 'Go to Visual Builder', to: '/visual-builder' },
  { id: 'nav-performance', label: 'Go to Performance Lab', to: '/performance' },
  { id: 'nav-realtime', label: 'Go to Realtime Lab', to: '/realtime' },
  { id: 'nav-observatory', label: 'Go to Observatory', to: '/observatory' },
  { id: 'nav-routes', label: 'Go to Routes', to: '/routes' },
  { id: 'nav-schemas', label: 'Go to Schemas', to: '/schemas' },
  { id: 'nav-runs', label: 'Go to Runs & Reports', to: '/runs' },
  { id: 'nav-activity', label: 'Go to Activity', to: '/activity' },
  { id: 'nav-logs', label: 'Go to Logs', to: '/logs' },
  { id: 'nav-settings', label: 'Go to Settings', to: '/settings' },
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
    const all: Command[] = NAV_COMMANDS.map((command) => ({
      id: command.id,
      label: command.label,
      section: 'Navigation',
      run: () => {
        navigate(command.to);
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
