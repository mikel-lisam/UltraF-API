import { useState } from 'react';

const WORKSPACES = ['Default workspace', 'Personal', 'Team'];

export function WorkspaceSwitcher() {
  const [workspace, setWorkspace] = useState(WORKSPACES[0]);
  return (
    <div className="workspace-switcher">
      <span className="muted text-sm">Workspace</span>
      <select value={workspace} onChange={(event) => setWorkspace(event.target.value)}>
        {WORKSPACES.map((w) => (
          <option key={w}>{w}</option>
        ))}
      </select>
    </div>
  );
}
