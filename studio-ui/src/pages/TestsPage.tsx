import { useState } from 'react';
import { useTests } from '../hooks/useTests';
import { TestBuilder } from '../components/testing/TestBuilder';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { emptyRequest } from '../types/request';
import { newId } from '../utils/id';
import { errorMessage } from '../utils/errors';
import type { TestCase } from '../types/testing';

const newTest = (): TestCase => ({
  name: 'New test',
  request: emptyRequest(),
  assertions: [{ id: newId(), type: 'status', expected: 200, operator: 'equals' }],
});

export function TestsPage() {
  const store = useTests();
  const [selected, setSelected] = useState<TestCase | null>(null);
  const [draft, setDraft] = useState<TestCase | null>(null);
  const [saving, setSaving] = useState(false);
  const [running, setRunning] = useState(false);
  const [actionError, setActionError] = useState<string | null>(null);
  const current = draft ?? selected;

  const save = async (): Promise<TestCase | null> => {
    if (!current) return null;
    setSaving(true);
    setActionError(null);
    try {
      const saved = current.id
        ? await store.update(current.id, current)
        : await store.create(current);
      setSelected(saved);
      setDraft(null);
      return saved;
    } catch (cause) {
      setActionError(errorMessage(cause));
      return null;
    } finally {
      setSaving(false);
    }
  };

  const run = async () => {
    if (!current) return;
    setRunning(true);
    setActionError(null);
    try {
      // Run exactly what is on screen: persist pending edits first so the
      // server never executes a stale stored version of the test.
      const saved = draft ? await save() : current;
      if (saved?.id) await store.run(saved.id);
    } catch (cause) {
      setActionError(errorMessage(cause));
    } finally {
      setRunning(false);
    }
  };

  const results = current
    ? store.results.filter((result) => result.name === current.name)
    : [];

  return (
    <div className="page">
      <header className="page-header">
        <h1>Tests</h1>
        <p>Create visual API tests and inspect their results.</p>
      </header>
      <div className="row" style={{ gap: '0.5rem', marginBottom: '1rem' }}>
        <button
          className="primary"
          type="button"
          onClick={() => {
            setDraft(newTest());
            setActionError(null);
          }}
        >
          New test
        </button>
        <button
          type="button"
          onClick={() => void save()}
          disabled={!current || saving}
        >
          {saving ? 'Saving…' : current?.id ? 'Save changes' : 'Save test'}
        </button>
      </div>
      {store.error && <ErrorState error={store.error} />}
      {actionError && <ErrorState error={actionError} />}
      {store.loading ? <LoadingState /> : (
        <div className="editor-layout">
          <div>
            <ul className="resource-list">
              {store.tests.map((test) => (
                <li key={test.id}>
                  <button onClick={() => { setSelected(test); setDraft(null); }}>{test.name}</button>
                </li>
              ))}
            </ul>
            {!store.tests.length && !current && <EmptyState title="No tests" description="Create your first API test." />}
          </div>
          {current && (
            <TestBuilder
              test={current}
              onChange={setDraft}
              onRun={() => void run()}
              running={running}
              results={results}
            />
          )}
        </div>
      )}
    </div>
  );
}
