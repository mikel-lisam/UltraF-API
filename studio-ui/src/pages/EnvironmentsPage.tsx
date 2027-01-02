import { useEffect, useState, type FormEvent } from 'react';
import { useEnvironments } from '../hooks/useEnvironments';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { SecretField } from '../components/security/SecretField';
import { newId } from '../utils/id';
import { errorMessage } from '../utils/errors';
import type { Environment } from '../types/environment';

interface VariableRow {
  id: string;
  key: string;
  value: string;
}

/** Parse `KEY=value` lines, splitting on the FIRST '=' so values keep any
 *  '=' characters they contain (tokens, URLs, base64 padding). */
function parseVariables(text: string): Record<string, string> {
  const variables: Record<string, string> = {};
  for (const line of text.split('\n')) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    const separator = trimmed.indexOf('=');
    if (separator === -1) {
      variables[trimmed] = '';
    } else {
      variables[trimmed.slice(0, separator).trim()] = trimmed.slice(separator + 1);
    }
  }
  return variables;
}

function EnvironmentCard({
  environment,
  onSave,
  onDelete,
}: {
  environment: Environment;
  onSave: (variables: Record<string, string>) => Promise<void>;
  onDelete: () => void;
}) {
  const [rows, setRows] = useState<VariableRow[]>(() =>
    Object.entries(environment.variables ?? {}).map(([key, value]) => ({ id: newId(), key, value })),
  );
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState('');

  // Adopt server-side values when they change underneath us (e.g. after a
  // save round-trip), without clobbering rows currently being edited.
  useEffect(() => {
    setRows((current) => {
      const asRecord = Object.fromEntries(
        current.filter((row) => row.key.trim()).map((row) => [row.key.trim(), row.value]),
      );
      return JSON.stringify(asRecord) === JSON.stringify(environment.variables ?? {})
        ? current
        : Object.entries(environment.variables ?? {}).map(([key, value]) => ({ id: newId(), key, value }));
    });
  }, [environment.variables]);

  const save = async () => {
    setSaving(true);
    setStatus('');
    try {
      const variables = Object.fromEntries(
        rows.filter((row) => row.key.trim()).map((row) => [row.key.trim(), row.value]),
      );
      await onSave(variables);
      setStatus('Saved');
    } catch (cause) {
      setStatus(errorMessage(cause));
    } finally {
      setSaving(false);
    }
  };

  return (
    <article className="card">
      <div className="row" style={{ justifyContent: 'space-between' }}>
        <h2 style={{ margin: 0 }}>{environment.name}</h2>
        <button className="danger sm" type="button" onClick={onDelete}>Delete</button>
      </div>
      <hr className="divider" />
      <div className="col" style={{ gap: '0.6rem' }}>
        {rows.map((row, index) => (
          <div className="row variable-row" style={{ gap: '0.5rem', alignItems: 'flex-end' }} key={row.id}>
            <input
              aria-label={`Variable ${index + 1} name`}
              placeholder="NAME"
              value={row.key}
              onChange={(event) =>
                setRows((current) => current.map((item, i) => (i === index ? { ...item, key: event.target.value } : item)))
              }
            />
            <SecretField
              label={`Variable ${index + 1} value`}
              value={row.value}
              onChange={(value) =>
                setRows((current) => current.map((item, i) => (i === index ? { ...item, value } : item)))
              }
            />
            <button
              className="ghost sm"
              type="button"
              onClick={() => setRows((current) => current.filter((_, i) => i !== index))}
            >
              Remove
            </button>
          </div>
        ))}
        {rows.length === 0 && <p className="muted text-sm">No variables</p>}
        <div className="row" style={{ gap: '0.5rem' }}>
          <button
            className="ghost sm"
            type="button"
            onClick={() => setRows((current) => [...current, { id: newId(), key: '', value: '' }])}
          >
            Add variable
          </button>
          <button className="primary sm" type="button" onClick={() => void save()} disabled={saving}>
            {saving ? 'Saving…' : 'Save variables'}
          </button>
          {status && <span className="muted text-sm">{status}</span>}
        </div>
      </div>
    </article>
  );
}

export function EnvironmentsPage() {
  const store = useEnvironments();
  const [name, setName] = useState('');
  const [variablesText, setVariablesText] = useState('');

  const create = async (event: FormEvent) => {
    event.preventDefault();
    if (!name.trim()) return;
    await store.create({ name: name.trim(), variables: parseVariables(variablesText) });
    setName('');
    setVariablesText('');
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Environments</h1>
        <p>Manage variables used by requests and tests. Variables are substituted as {'{{NAME}}'} at execution time.</p>
      </header>
      <div className="panel" style={{ padding: '1.25rem', marginBottom: '1rem' }}>
        <form className="col" style={{ gap: '0.75rem' }} onSubmit={create}>
          <input
            aria-label="Environment name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="Environment name"
          />
          <textarea
            aria-label="Initial variables"
            value={variablesText}
            onChange={(event) => setVariablesText(event.target.value)}
            placeholder={'APP_URL=https://example.com\nAPI_TOKEN=…'}
            rows={3}
          />
          <div>
            <button className="primary" type="submit">Create environment</button>
          </div>
        </form>
      </div>
      {store.error && <ErrorState error={store.error} />}
      {store.loading ? (
        <LoadingState />
      ) : store.environments.length ? (
        <div className="card-grid">
          {store.environments.map((environment) => (
            <EnvironmentCard
              key={environment.id}
              environment={environment}
              onSave={(variables) => store.update(environment.id, { name: environment.name, variables }).then(() => undefined)}
              onDelete={() => void store.remove(environment.id)}
            />
          ))}
        </div>
      ) : (
        <EmptyState title="No environments" description="Create an environment for your requests." />
      )}
    </div>
  );
}
