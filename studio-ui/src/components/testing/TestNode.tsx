import type { TestCase } from '../../types/testing';

export function TestNode({ test, selected = false, onSelect }: { test: TestCase; selected?: boolean; onSelect?: () => void }) {
  return <button type="button" className={`test-node ${selected ? 'selected' : ''}`} onClick={onSelect}><strong>{test.name}</strong><span>{test.request.method} {test.request.url}</span></button>;
}
