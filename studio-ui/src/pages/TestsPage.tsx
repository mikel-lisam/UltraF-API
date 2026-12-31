import { useState } from 'react';
import { useTests } from '../hooks/useTests';
import { TestBuilder } from '../components/testing/TestBuilder';
import { EmptyState } from '../components/common/EmptyState';
import { ErrorState } from '../components/common/ErrorState';
import { LoadingState } from '../components/common/LoadingState';
import { emptyRequest } from '../types/request';
import type { TestCase } from '../types/testing';

const newTest = (): TestCase => ({
  name: 'New test',
  request: emptyRequest(),
  assertions: [{ id: crypto.randomUUID(), type: 'status', expected: 200, operator: 'equals' }],
});

export function TestsPage() {
  const store = useTests();
  const [selected, setSelected] = useState<TestCase | null>(null);
  const [draft, setDraft] = useState<TestCase | null>(null);
  const current = draft ?? selected;
  const run = async () => {
    if (current?.id) await store.run(current.id);
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Tests</h1>
        <p>Create visual API tests and inspect their results.</p>
      </header>
      <button className="primary" onClick={() => setDraft(newTest())}>New test</button>
      {store.error && <ErrorState error={store.error} />}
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
          {current && <TestBuilder test={current} onChange={setDraft} onRun={run} running={false} results={store.results} />}
        </div>
      )}
    </div>
  );
}
