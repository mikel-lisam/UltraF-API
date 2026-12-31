import { useEffect } from 'react';

interface ShortcutHandlers {
  onCommandPalette: () => void;
  onActivityToggle: () => void;
  onExecute?: () => void;
  onSave?: () => void;
}

/** Register global keyboard shortcuts (spec §25.6). */
export function useKeyboardShortcuts({
  onCommandPalette,
  onActivityToggle,
  onExecute,
  onSave,
}: ShortcutHandlers) {
  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      const mod = event.metaKey || event.ctrlKey;
      if (!mod) return;
      const key = event.key.toLowerCase();

      if (key === 'k') {
        event.preventDefault();
        onCommandPalette();
      } else if (key === 'j') {
        event.preventDefault();
        onActivityToggle();
      } else if (key === 'enter' && onExecute) {
        event.preventDefault();
        onExecute();
      } else if (key === 's' && onSave) {
        event.preventDefault();
        onSave();
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [onCommandPalette, onActivityToggle, onExecute, onSave]);
}
