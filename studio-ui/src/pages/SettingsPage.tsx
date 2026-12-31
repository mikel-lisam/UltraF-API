import { useState } from 'react';
import { SecretField } from '../components/security/SecretField';
import { AccessWarning } from '../components/security/AccessWarning';

export function SettingsPage() {
  const [secret, setSecret] = useState('');
  return <div className="page"><header className="page-header"><h1>Settings</h1><p>Configure Studio security and workspace preferences.</p></header><AccessWarning /><label>Workspace name <input defaultValue="Default workspace" /></label><SecretField label="Studio signing secret" value={secret} onChange={setSecret} /><button className="primary" onClick={() => undefined}>Save settings</button></div>;
}
