import { useState } from 'react';

const WORKSPACES = ['Default workspace', 'Personal', 'Team'];
const STORAGE_KEY = 'ultraf-studio-workspace';

function initialWorkspace(): string {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved && WORKSPACES.includes(saved)) return saved;
  } catch {
    /* storage unavailable (private mode) — fall through to the default */
  }
  return WORKSPACES[0];
}

export function WorkspaceSwitcher() {
  const [workspace, setWorkspace] = useState(initialWorkspace);

  const change = (value: string) => {
    setWorkspace(value);
    try {
      localStorage.setItem(STORAGE_KEY, value);
    } catch {
      /* storage unavailable — the label simply will not persist */
    }
  };

  return (
    <div className="workspace-switcher">
      <span className="muted text-sm">Workspace</span>
      <select
        value={workspace}
        onChange={(event) => change(event.target.value)}
        aria-label="Workspace (browser-local label)"
        title="Saved in this browser only — Studio data is not partitioned by workspace yet"
      >
        {WORKSPACES.map((w) => (
          <option key={w}>{w}</option>
        ))}
      </select>
    </div>
  );
}
