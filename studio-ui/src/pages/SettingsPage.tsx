import { useEffect, useState } from 'react';
import { apiClient } from '../services/api-client';
import { SecretField } from '../components/security/SecretField';
import { AccessWarning } from '../components/security/AccessWarning';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { createBackup, restoreBackup } from '../features/backup/backup-api';
import { errorMessage } from '../utils/errors';

interface StudioSettings {
  enabled: boolean;
  authentication_required: boolean;
  browser_execution_enabled: boolean;
  native_execution_enabled: boolean;
  csrf_enabled?: boolean;
  max_history?: number;
  max_response_bytes?: number;
  max_execution_seconds?: number;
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
  const [status, setStatus] = useState('');
  const [savingSecret, setSavingSecret] = useState(false);

  useEffect(() => {
    apiClient.get<StudioSettings>('/settings').then(setSettings).catch(setError);
  }, []);

  // Toggles are persisted to the server immediately (PUT /studio/settings);
  // the server is the source of truth — nothing is kept in localStorage.
  const persist = async (patch: Partial<StudioSettings>) => {
    const previous = settings;
    setSettings((current) => (current ? { ...current, ...patch } : current));
    setStatus('');
    try {
      const saved = await apiClient.put<StudioSettings>('/settings', patch);
      setSettings(saved);
      setStatus('Settings saved');
    } catch (cause) {
      setSettings(previous);
      setStatus(errorMessage(cause));
    }
  };

  const saveSecret = async () => {
    if (!secret) {
      setStatus('Enter a signing secret to save one');
      return;
    }
    setSavingSecret(true);
    setStatus('');
    try {
      // The secret is write-only: the server uses it but never returns it.
      const saved = await apiClient.put<StudioSettings>('/settings', { secret_key: secret });
      setSettings(saved);
      setSecret('');
      setStatus('Signing secret updated (it is never sent back to the browser)');
    } catch (cause) {
      setStatus(errorMessage(cause));
    } finally {
      setSavingSecret(false);
    }
  };

  const reset = async () => {
    setStatus('');
    try {
      const saved = await apiClient.put<StudioSettings>('/settings', {
        enabled: true,
        authentication_required: true,
        browser_execution_enabled: false,
        native_execution_enabled: true,
      });
      setSettings(saved);
      setStatus('Settings reset to server defaults');
    } catch (cause) {
      setStatus(errorMessage(cause));
    }
  };

  const handleBackup = async () => {
    setBackupBusy(true);
    setStatus('');
    try {
      const result = await createBackup();
      setStatus(`Backup created (${result.name ?? result.path})`);
    } catch (cause) {
      setStatus(errorMessage(cause));
    } finally {
      setBackupBusy(false);
    }
  };

  const handleRestore = async () => {
    if (!window.confirm('Restore the Studio database from the latest backup? Current data will be replaced.')) {
      return;
    }
    setRestoreBusy(true);
    setStatus('');
    try {
      const result = await restoreBackup('latest');
      setStatus(`Workspace restored from ${result.name ?? 'latest backup'}`);
      const refreshed = await apiClient.get<StudioSettings>('/settings').catch(() => null);
      if (refreshed) setSettings(refreshed);
    } catch (cause) {
      setStatus(errorMessage(cause));
    } finally {
      setRestoreBusy(false);
    }
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Settings</h1>
        <p>Configure Studio security and workspace preferences. Changes are saved to the server immediately.</p>
      </header>
      <AccessWarning />

      {error ? <ErrorState error={error} /> : !settings ? <LoadingState /> : (
        <div className="col" style={{ gap: '1rem' }}>
          <section className="panel">
            <div className="panel-header"><h2>Studio</h2></div>
            <div className="panel-body">
              <ToggleSwitch label="Studio enabled" value={settings.enabled} onChange={(v) => void persist({ enabled: v })} />
              <ToggleSwitch label="Authentication required" value={settings.authentication_required} onChange={(v) => void persist({ authentication_required: v })} />
              <ToggleSwitch label="Browser execution" value={settings.browser_execution_enabled} onChange={(v) => void persist({ browser_execution_enabled: v })} />
              <ToggleSwitch label="Native execution" value={settings.native_execution_enabled} onChange={(v) => void persist({ native_execution_enabled: v })} />
              {settings.csrf_enabled != null && (
                <ToggleSwitch label="CSRF protection" value={settings.csrf_enabled} onChange={(v) => void persist({ csrf_enabled: v })} />
              )}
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
              {settings.max_execution_seconds != null && (
                <div className="toggle-row">
                  <span className="toggle-label">Max execution seconds</span>
                  <strong>{settings.max_execution_seconds}</strong>
                </div>
              )}
            </div>
          </section>

          <section className="panel">
            <div className="panel-header"><h2>Security</h2></div>
            <div className="panel-body col" style={{ gap: '0.9rem' }}>
              <SecretField label="Studio signing secret" value={secret} onChange={setSecret} />
              <div className="row" style={{ gap: '0.75rem', justifyContent: 'center' }}>
                <button className="primary" type="button" onClick={() => void saveSecret()} disabled={savingSecret}>
                  {savingSecret ? 'Saving…' : 'Save signing secret'}
                </button>
                <button className="ghost sm" type="button" onClick={() => void reset()}>Reset to defaults</button>
              </div>
            </div>
          </section>

          <section className="panel">
            <div className="panel-header"><h2>Backup</h2></div>
            <div className="panel-body col" style={{ gap: '0.9rem' }}>
              <div className="row-wrap" style={{ gap: '0.75rem', justifyContent: 'center' }}>
                <button className="ghost sm" type="button" onClick={() => void handleBackup()} disabled={backupBusy}>
                  {backupBusy ? 'Creating…' : 'Create backup'}
                </button>
                <button className="ghost sm" type="button" onClick={() => void handleRestore()} disabled={restoreBusy}>
                  {restoreBusy ? 'Restoring…' : 'Restore latest backup'}
                </button>
              </div>
              {status && <span className="muted text-sm" role="status">{status}</span>}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
