import { useEffect, useState } from 'react';
import type { KeyValue } from '../../types/request';
import { newId } from '../../utils/id';

function toRows(query: Record<string, string>): KeyValue[] {
  return Object.entries(query).map(([key, value]) => ({ id: newId(), key, value, enabled: true }));
}

function toRecord(rows: KeyValue[]): Record<string, string> {
  return Object.fromEntries(
    rows.filter((row) => row.key).map((row) => [row.key, row.value]),
  );
}

export function QueryEditor({ query, onChange }: { query: Record<string, string>; onChange: (query: Record<string, string>) => void }) {
  // Local row state (keyed by stable row id, not by parameter name) so
  // renaming a parameter does not remount its input and lose the cursor,
  // and so an empty draft row can exist before it has a name.
  const [rows, setRows] = useState<KeyValue[]>(() => toRows(query));

  useEffect(() => {
    setRows((current) =>
      JSON.stringify(toRecord(current)) === JSON.stringify(query) ? current : toRows(query),
    );
  }, [query]);

  const commit = (next: KeyValue[]) => {
    setRows(next);
    onChange(toRecord(next));
  };

  return (
    <fieldset>
      <legend>Query parameters</legend>
      {rows.map((row, index) => (
        <div className="key-value-row" key={row.id}>
          <input
            aria-label={`Query ${index + 1} name`}
            value={row.key}
            onChange={(event) => commit(rows.map((item, i) => (i === index ? { ...item, key: event.target.value } : item)))}
          />
          <input
            aria-label={`Query ${index + 1} value`}
            value={row.value}
            onChange={(event) => commit(rows.map((item, i) => (i === index ? { ...item, value: event.target.value } : item)))}
          />
          <button type="button" onClick={() => commit(rows.filter((_, i) => i !== index))}>Remove</button>
        </div>
      ))}
      <button type="button" onClick={() => commit([...rows, { id: newId(), key: '', value: '', enabled: true }])}>
        Add parameter
      </button>
    </fieldset>
  );
}
