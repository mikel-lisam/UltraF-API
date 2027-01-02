import { useEffect, useState } from 'react';
import { TestCanvas } from '../components/testing/TestCanvas';
import { TestInspector } from '../components/testing/TestInspector';
import { TestBuilder } from '../components/testing/TestBuilder';
import { emptyRequest } from '../types/request';
import { newId } from '../utils/id';
import type { TestCase } from '../types/testing';

const STORAGE_KEY = 'ultraf-visual-builder-steps';

function loadSteps(): TestCase[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as TestCase[];
    if (!Array.isArray(parsed)) return [];
    return parsed.map((step) => ({ ...step, id: step.id ?? newId() }));
  } catch {
    return [];
  }
}

export function VisualBuilderPage() {
  const [tests, setTests] = useState<TestCase[]>(loadSteps);
  const [selectedId, setSelectedId] = useState<string | undefined>(undefined);

  // Steps persist in this browser so a composed sequence survives
  // navigation; they are not executed from here (use Test Center for runs).
  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(tests));
    } catch {
      /* storage unavailable — steps simply will not persist */
    }
  }, [tests]);

  const selected = tests.find((test) => test.id === selectedId) ?? null;

  const add = () => {
    const test: TestCase = {
      id: newId(),
      name: `Step ${tests.length + 1}`,
      request: emptyRequest(),
      assertions: [],
    };
    setTests((items) => [...items, test]);
    setSelectedId(test.id);
  };

  const update = (next: TestCase) => {
    setTests((items) => items.map((item) => (item.id === next.id ? next : item)));
  };

  return (
    <div className="page">
      <header className="page-header">
        <h1>Visual test builder</h1>
        <p>Compose a sequence of API requests and assertions.</p>
      </header>
      <div className="row" style={{ gap: '0.75rem', marginBottom: '1rem' }}>
        <button className="primary" type="button" onClick={add}>Add step</button>
        <span className="muted text-sm">Steps are kept in this browser only — open Test Center to save and run tests.</span>
      </div>
      <div className="editor-layout">
        <TestCanvas tests={tests} selectedId={selected?.id} onSelect={(test) => setSelectedId(test.id)} />
        {selected ? (
          <TestBuilder test={selected} onChange={update} />
        ) : (
          <TestInspector test={{ name: 'Select a step', request: emptyRequest(), assertions: [] }} onChange={() => undefined} />
        )}
      </div>
    </div>
  );
}
