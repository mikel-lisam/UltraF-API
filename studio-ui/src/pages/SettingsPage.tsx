import { useEffect, useState } from 'react';
import { apiClient } from '../services/api-client';
import { SecretField } from '../components/security/SecretField';
import { AccessWarning } from '../components/security/AccessWarning';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { createBackup, restoreBackup } from '../features/backup/backup-api';

interface StudioSettings {
  enabled: boolean;
  authentication_required: boolean;
  browser_execution_enabled: boolean;
  native_execution_enabled: boolean;
  max_history?: number;
  max_response_bytes?: number;
}

const STORAGE_KEY = 'ultraf-studio-settings';

function loadLocal(): Partial<StudioSettings> {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) as Partial<StudioSettings> : {};
  } catch {
    return {};
  }
}

function ToggleSwitch({
  label,
  value,
  onChange,
}: {
  label: string;
  value: boolean;
  onChange: (next: boolean) => void;
}) {
  return (
    <div className="toggle-row">
      <span className="toggle-label">{label}</span>
      <button
        type="button"
        className="toggle-switch"
        role="switch"
        aria-checked={value}
        aria-label={label}
        onClick={() => onChange(!value)}
      >
        <span className="toggle-knob" />
      </button>
    </div>
  );
}

export function SettingsPage() {
  const [settings, setSettings] = useState<StudioSettings | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [secret, setSecret] = useState('');
  const [backupBusy, setBackupBusy] = useState(false);
  const [restoreBusy, setRestoreBusy] = useState(false);
  const [backupStatus, setBackupStatus] = useState<string>('');

  const handleBackup = async () => {
    setBackupBusy(true);
    setBackupStatus('');
    try {
      const result = await createBackup();
      setBackupStatus(`Backup created at ${result.path}`);
    } catch (cause) {
      setBackupStatus(cause instanceof Error ? cause.message : 'Backup failed');
    } finally {
      setBackupBusy(false);
    }
  };

  const handleRestore = async () => {
    setRestoreBusy(true);
    setBackupStatus('');
    try {
      await restoreBackup('/tmp/ultraf-studio-backup.json');
      setBackupStatus('Workspace restored from backup');
      await apiClient.get<StudioSettings>('/settings').then(setSettings).catch(() => undefined);
    } catch (cause) {
      setBackupStatus(cause instanceof Error ? cause.message : 'Restore failed');
    } finally {
      setRestoreBusy(false);
    }
  };

  useEffect(() => {
    apiClient.get<StudioSettings>('/settings')
      .then((remote) => setSettings({ ...remote, ...loadLocal() }))
      .catch(setError);
  }, []);

  const update = (patch: Partial<StudioSettings>) => {
    setSettings((current) => {
      const next = current ? { ...current, ...patch } : current;
      if (next) localStorage.setItem(STORAGE_KEY, JSON.stringify(patch));
      return next;
    });
  };

  const reset = () => {
    localStorage.removeItem(STORAGE_KEY);
    setSettings((current) => (current ? { ...current, enabled: true, authentication_required: false, browser_execution_enabled: true, native_execution_enabled: true } : current));
    setBackupStatus('Settings reset to defaults');
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Settings</h1>
        <p>Configure Studio security and workspace preferences.</p>
      </header>
      <AccessWarning />

      {error ? <ErrorState error={error} /> : !settings ? <LoadingState /> : (
        <div className="col" style={{ gap: '1rem' }}>
          <section className="panel">
            <div className="panel-header"><h2>Studio</h2></div>
            <div className="panel-body">
              <ToggleSwitch label="Studio enabled" value={settings.enabled} onChange={(v) => update({ enabled: v })} />
              <ToggleSwitch label="Authentication required" value={settings.authentication_required} onChange={(v) => update({ authentication_required: v })} />
              <ToggleSwitch label="Browser execution" value={settings.browser_execution_enabled} onChange={(v) => update({ browser_execution_enabled: v })} />
              <ToggleSwitch label="Native execution" value={settings.native_execution_enabled} onChange={(v) => update({ native_execution_enabled: v })} />
              {settings.max_history != null && (
                <div className="toggle-row">
                  <span className="toggle-label">Max history entries</span>
                  <strong>{settings.max_history}</strong>
                </div>
              )}
              {settings.max_response_bytes != null && (
                <div className="toggle-row">
                  <span className="toggle-label">Max response bytes</span>
                  <strong className="text-mono">{settings.max_response_bytes}</strong>
                </div>
              )}
            </div>
          </section>

          <section className="panel">
            <div className="panel-header"><h2>Security</h2></div>
            <div className="panel-body col" style={{ gap: '0.9rem' }}>
              <SecretField label="Studio signing secret" value={secret} onChange={setSecret} />
              <div className="row" style={{ gap: '0.75rem', justifyContent: 'center' }}>
                <button className="primary" type="button" onClick={() => setBackupStatus('Settings saved locally')}>Save settings</button>
                <button className="ghost sm" type="button" onClick={reset}>Reset to defaults</button>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="panel-header"><h2>Workspace</h2></div>
            <div className="panel-body col" style={{ gap: '0.9rem' }}>
              <label style={{ textAlign: 'center' }}>
                Workspace name
                <input defaultValue="Default workspace" />
              </label>
              <div className="row-wrap" style={{ gap: '0.75rem', justifyContent: 'center', marginTop: '0.5rem' }}>
                <button className="ghost sm" type="button" onClick={handleBackup} disabled={backupBusy}>
                  {backupBusy ? 'Creating…' : 'Create backup'}
                </button>
                <button className="ghost sm" type="button" onClick={handleRestore} disabled={restoreBusy}>
                  {restoreBusy ? 'Restoring…' : 'Restore from backup'}
                </button>
                {backupStatus && <span className="muted text-sm">{backupStatus}</span>}
              </div>
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
