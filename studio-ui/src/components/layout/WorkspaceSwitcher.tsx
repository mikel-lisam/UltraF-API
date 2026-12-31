import { useState } from 'react';

export function WorkspaceSwitcher() {
  const [workspace, setWorkspace] = useState('Default workspace');
  return <label className="workspace-switcher">Workspace <select value={workspace} onChange={(event) => setWorkspace(event.target.value)}><option>Default workspace</option><option>Personal</option><option>Team</option></select></label>;
}
