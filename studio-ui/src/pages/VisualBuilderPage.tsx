import { useState } from 'react';
import { TestCanvas } from '../components/testing/TestCanvas';
import { TestInspector } from '../components/testing/TestInspector';
import { TestBuilder } from '../components/testing/TestBuilder';
import { emptyRequest } from '../types/request';
import type { TestCase } from '../types/testing';

export function VisualBuilderPage() {
  const [tests, setTests] = useState<TestCase[]>([]);
  const [selected, setSelected] = useState<TestCase | null>(null);
  const add = () => { const test: TestCase = { name: `Step ${tests.length + 1}`, request: emptyRequest(), assertions: [] }; setTests((items) => [...items, test]); setSelected(test); };
  const update = (next: TestCase) => { setSelected(next); setTests((items) => items.map((item) => item === selected ? next : item)); };
  return <div className="page"><header className="page-header"><h1>Visual test builder</h1><p>Compose a sequence of API requests and assertions.</p></header><button className="primary" onClick={add}>Add step</button><div className="editor-layout"><TestCanvas tests={tests} selectedId={selected?.name} onSelect={setSelected} />{selected ? <TestBuilder test={selected} onChange={update} /> : <TestInspector test={{ name: 'Select a step', request: emptyRequest(), assertions: [] }} onChange={() => undefined} />}</div></div>;
}
