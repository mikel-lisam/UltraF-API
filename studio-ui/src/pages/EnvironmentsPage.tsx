import { useState, type FormEvent } from 'react';
import { useEnvironments } from '../hooks/useEnvironments';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { SecretField } from '../components/security/SecretField';

export function EnvironmentsPage() {
  const store = useEnvironments();
  const [name, setName] = useState('');
  const [variable, setVariable] = useState('');
  const create = async (event: FormEvent) => { event.preventDefault(); if (!name.trim()) return; await store.create({ name: name.trim(), variables: variable ? { APP_URL: variable } : {} }); setName(''); setVariable(''); };
  return <div className="page"><header className="page-header"><h1>Environments</h1><p>Manage variables used by requests and tests.</p></header><form className="inline-form" onSubmit={create}><input aria-label="Environment name" value={name} onChange={(event) => setName(event.target.value)} placeholder="Environment name" /><input aria-label="Initial variable" value={variable} onChange={(event) => setVariable(event.target.value)} placeholder="APP_URL=https://example.com" /><button className="primary">Create</button></form>{store.error && <ErrorState error={store.error} />}{store.loading ? <LoadingState /> : store.environments.length ? <div className="card-grid">{store.environments.map((environment) => <article className="card" key={environment.id}><h2>{environment.name}</h2><dl>{Object.entries(environment.variables).map(([key, value]) => <div key={key}><dt>{key}</dt><dd><SecretField value={value} onChange={() => undefined} label={key} /></dd></div>)}</dl><button className="danger" onClick={() => void store.remove(environment.id)}>Delete</button></article>)}</div> : <EmptyState title="No environments" description="Create an environment for your requests." />}</div>;
}
