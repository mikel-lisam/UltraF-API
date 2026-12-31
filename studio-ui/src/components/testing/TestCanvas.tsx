import type { TestCase } from '../../types/testing';
import { TestNode } from './TestNode';

export function TestCanvas({ tests, selectedId, onSelect }: { tests: TestCase[]; selectedId?: string; onSelect: (test: TestCase) => void }) {
  return <div className="test-canvas">{tests.map((test, index) => <TestNode key={test.id ?? index} test={test} selected={test.id === selectedId} onSelect={() => onSelect(test)} />)}{!tests.length && <p>Add a request to start building a test.</p>}</div>;
}
