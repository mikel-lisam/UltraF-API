import { useState, type FormEvent } from 'react';
import { useCollections } from '../hooks/useCollections';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { SearchInput } from '../components/common/SearchInput';
import { ConfirmDialog } from '../components/common/ConfirmDialog';

export function CollectionsPage() {
  const store = useCollections();
  const [name, setName] = useState('');
  const [search, setSearch] = useState('');
  const [removeId, setRemoveId] = useState<string | null>(null);
  const create = async (event: FormEvent) => { event.preventDefault(); if (!name.trim()) return; await store.create({ name: name.trim(), requests: [] }); setName(''); };
  const visible = store.collections.filter((collection) => collection.name.toLowerCase().includes(search.toLowerCase()));
  return <div className="page"><header className="page-header"><h1>Collections</h1><p>Organize requests into reusable collections.</p></header><form className="inline-form" onSubmit={create}><input aria-label="Collection name" value={name} onChange={(event) => setName(event.target.value)} placeholder="New collection" /><button className="primary">Create</button></form><SearchInput value={search} onChange={setSearch} placeholder="Search collections" />{store.error && <ErrorState error={store.error} />}{store.loading ? <LoadingState /> : visible.length ? <ul className="resource-list">{visible.map((collection) => <li key={collection.id}><div><h2>{collection.name}</h2><p>{collection.requests.length} requests</p></div><button className="danger" onClick={() => setRemoveId(collection.id)}>Delete</button></li>)}</ul> : <EmptyState title="No collections" description="Create a collection to get started." />}<ConfirmDialog open={removeId !== null} title="Delete collection?" message="This action cannot be undone." onCancel={() => setRemoveId(null)} onConfirm={async () => { if (removeId) await store.remove(removeId); setRemoveId(null); }} /></div>;
}
