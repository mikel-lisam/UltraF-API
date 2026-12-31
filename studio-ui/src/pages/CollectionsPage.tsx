import { useState, type FormEvent } from 'react';
import { useCollections } from '../hooks/useCollections';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { SearchInput } from '../components/common/SearchInput';
import { ConfirmDialog } from '../components/common/ConfirmDialog';
import { exportCollection } from '../services/export-service';
import { exportStudioData, importStudioData, type StudioExportPayload } from '../features/backup/backup-api';
import type { Collection } from '../types/collection';

export function CollectionsPage() {
  const store = useCollections();
  const [name, setName] = useState('');
  const [search, setSearch] = useState('');
  const [removeId, setRemoveId] = useState<string | null>(null);
  const [importing, setImporting] = useState(false);
  const [importError, setImportError] = useState<string | null>(null);

  const create = async (event: FormEvent) => {
    event.preventDefault();
    if (!name.trim()) return;
    await store.create({ name: name.trim(), requests: [] });
    setName('');
  };

  const exportAll = async () => {
    const payload = await exportStudioData();
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = 'ultraf-studio-export.json';
    anchor.click();
    URL.revokeObjectURL(url);
  };

  const importCollection = () => {
    setImporting(true);
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json,application/json';
    input.onchange = async () => {
      const file = input.files?.[0];
      if (!file) {
        setImporting(false);
        return;
      }
      try {
        const parsed = JSON.parse(await file.text()) as Partial<StudioExportPayload>;
        await importStudioData({
          format: 'ultraf-studio-export',
          version: 1,
          collections: parsed.collections ?? [],
          environments: parsed.environments ?? [],
          requests: parsed.requests ?? [],
          tests: parsed.tests ?? [],
        });
        await store.refresh();
      } catch (cause) {
        setImportError(cause instanceof Error ? cause.message : 'Import failed');
      } finally {
        setImporting(false);
      }
    };
    input.click();
  };

  const visible = store.collections.filter((collection) =>
    collection.name.toLowerCase().includes(search.toLowerCase()),
  );

  return (
    <div className="page">
      <header className="page-header">
        <div className="page-header-row">
          <div>
            <h1>Collections</h1>
            <p>Organize, export, and import reusable request collections.</p>
          </div>
          <div className="row" style={{ gap: '0.5rem' }}>
            <button className="ghost sm" type="button" onClick={importCollection} disabled={importing}>Import</button>
            <button className="ghost sm" type="button" onClick={exportAll}>Export all</button>
          </div>
        </div>
      </header>

      <div className="panel" style={{ padding: '1.25rem', marginBottom: '1rem' }}>
        <form className="inline-form" onSubmit={create}>
          <input
            aria-label="Collection name"
            value={name}
            onChange={(event) => setName(event.target.value)}
            placeholder="New collection"
          />
          <button className="primary" type="submit">Create</button>
        </form>
        <SearchInput value={search} onChange={setSearch} placeholder="Search collections" />
      </div>

      {store.error && <ErrorState error={store.error} />}
      {importError && <ErrorState error={importError} />}
      {store.loading ? (
        <LoadingState />
      ) : visible.length ? (
        <div className="panel">
          <div className="panel-body" style={{ padding: 0 }}>
            <ul className="resource-list">
              {visible.map((collection) => (
                <li key={collection.id}>
                  <div className="row" style={{ gap: '1rem', alignItems: 'center' }}>
                    <span className="brand-mark" style={{ width: '2rem', height: '2rem' }}>
                      <span style={{ display: 'grid', placeItems: 'center', width: '100%', height: '100%', fontSize: '0.9rem' }}>☰</span>
                    </span>
                    <div>
                      <strong>{collection.name}</strong>
                      <p className="muted text-sm" style={{ margin: '0.2rem 0 0' }}>{collection.requests.length} requests</p>
                    </div>
                  </div>
                  <div className="row" style={{ gap: '0.5rem' }}>
                    <button className="ghost sm" type="button" onClick={() => exportCollection(collection)}>Export</button>
                    <button className="danger sm" onClick={() => setRemoveId(collection.id)}>Delete</button>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      ) : (
        <EmptyState title="No collections" description="Create a collection to get started." />
      )}
      <ConfirmDialog
        open={removeId !== null}
        title="Delete collection?"
        message="This action cannot be undone."
        onCancel={() => setRemoveId(null)}
        onConfirm={async () => { if (removeId) await store.remove(removeId); setRemoveId(null); }}
      />
    </div>
  );
}
