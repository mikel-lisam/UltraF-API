import type { TestCase } from '../../types/testing';
import { newId } from '../../utils/id';
import { AssertionEditor } from './AssertionEditor';

export function TestInspector({ test, onChange }: { test: TestCase; onChange: (test: TestCase) => void }) {
  return <aside className="test-inspector"><h3>Test inspector</h3><label>Name <input value={test.name} onChange={(event) => onChange({ ...test, name: event.target.value })} /></label><h4>Assertions</h4>{test.assertions.map((assertion, index) => <AssertionEditor key={assertion.id} assertion={assertion} onChange={(next) => onChange({ ...test, assertions: test.assertions.map((item, i) => i === index ? next : item) })} onRemove={() => onChange({ ...test, assertions: test.assertions.filter((_, i) => i !== index) })} />)}<button type="button" onClick={() => onChange({ ...test, assertions: [...test.assertions, { id: newId(), type: 'status', expected: 200, operator: 'equals' }] })}>Add assertion</button></aside>;
}
