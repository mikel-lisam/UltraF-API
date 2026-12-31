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

function Toggle({ label, value }: { label: string; value: boolean }) {
  return (
    <div className="row" style={{ justifyContent: 'space-between' }}>
      <span>{label}</span>
      <span className={`status-badge ${value ? 'success' : 'warning'}`}>
        {value ? 'Enabled' : 'Disabled'}
      </span>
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
    apiClient.get<StudioSettings>('/settings').then(setSettings).catch(setError);
  }, []);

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
            <div className="panel-body col" style={{ gap: '0.75rem' }}>
              <Toggle label="Studio enabled" value={settings.enabled} />
              <Toggle label="Authentication required" value={settings.authentication_required} />
              <Toggle label="Browser execution" value={settings.browser_execution_enabled} />
              <Toggle label="Native execution" value={settings.native_execution_enabled} />
              {settings.max_history != null && (
                <div className="row" style={{ justifyContent: 'space-between' }}>
                  <span>Max history entries</span><strong>{settings.max_history}</strong>
                </div>
              )}
              {settings.max_response_bytes != null && (
                <div className="row" style={{ justifyContent: 'space-between' }}>
                  <span>Max response bytes</span><strong className="text-mono">{settings.max_response_bytes}</strong>
                </div>
              )}
            </div>
          </section>

          <section className="panel">
            <div className="panel-header"><h2>Security</h2></div>
            <div className="panel-body col" style={{ gap: '0.9rem' }}>
              <SecretField label="Studio signing secret" value={secret} onChange={setSecret} />
              <div>
                <button className="primary" type="button" onClick={() => undefined}>Save settings</button>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="panel-header"><h2>Workspace</h2></div>
            <div className="panel-body col" style={{ gap: '0.9rem' }}>
              <label>
                Workspace name
                <input defaultValue="Default workspace" />
              </label>
              <div className="row-wrap" style={{ gap: '0.75rem', marginTop: '0.5rem' }}>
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
