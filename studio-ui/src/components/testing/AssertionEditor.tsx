import type { AssertionOperator, TestAssertion } from '../../types/testing';

const OPERATORS: { value: AssertionOperator; label: string }[] = [
  { value: 'equals', label: 'equals' },
  { value: 'not_equals', label: 'not equals' },
  { value: 'contains', label: 'contains' },
  { value: 'greater_than', label: 'greater than' },
  { value: 'less_than', label: 'less than' },
];

/**
 * Assertions are edited as text, but status/length expectations should be
 * stored as numbers so `200 === "200"` does not fail every run.  Numeric
 * input for numeric comparisons becomes a number; everything else stays a
 * string (the backend also coerces defensively).
 */
function parseExpected(raw: string, type: TestAssertion['type']): unknown {
  const trimmed = raw.trim();
  if (trimmed === '') return raw;
  if (type === 'status') {
    const status = Number(trimmed);
    return Number.isNaN(status) ? raw : status;
  }
  if (/^-?\d+$/.test(trimmed) || /^-?\d*\.\d+$/.test(trimmed)) return Number(trimmed);
  return raw;
}

export function AssertionEditor({ assertion, onChange, onRemove }: { assertion: TestAssertion; onChange: (assertion: TestAssertion) => void; onRemove?: () => void }) {
  return (
    <div className="assertion-editor">
      <select
        aria-label="Assertion type"
        value={assertion.type}
        onChange={(event) => onChange({ ...assertion, type: event.target.value as TestAssertion['type'] })}
      >
        <option value="status">Status</option>
        <option value="json">JSON</option>
        <option value="json_path">JSON path</option>
        <option value="header">Header</option>
        <option value="text">Text</option>
      </select>
      <input
        aria-label="Assertion path"
        placeholder="Path or header"
        value={assertion.path ?? ''}
        onChange={(event) => onChange({ ...assertion, path: event.target.value })}
      />
      <select
        aria-label="Assertion operator"
        value={assertion.operator}
        onChange={(event) => onChange({ ...assertion, operator: event.target.value as AssertionOperator })}
      >
        {OPERATORS.map((operator) => (
          <option key={operator.value} value={operator.value}>{operator.label}</option>
        ))}
      </select>
      <input
        aria-label="Expected value"
        value={assertion.expected == null ? '' : String(assertion.expected)}
        onChange={(event) => onChange({ ...assertion, expected: parseExpected(event.target.value, assertion.type) })}
      />
      {onRemove && <button type="button" onClick={onRemove}>Remove</button>}
    </div>
  );
}
