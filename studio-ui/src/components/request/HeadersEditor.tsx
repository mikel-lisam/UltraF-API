import { useEffect, useState } from 'react';
import type { KeyValue } from '../../types/request';
import { newId } from '../../utils/id';

function toRows(headers: Record<string, string>): KeyValue[] {
  return Object.entries(headers).map(([key, value]) => ({ id: newId(), key, value, enabled: true }));
}

function toRecord(rows: KeyValue[]): Record<string, string> {
  return Object.fromEntries(
    rows.filter((row) => row.enabled && row.key).map((row) => [row.key, row.value]),
  );
}

export function HeadersEditor({ headers, onChange }: { headers: Record<string, string>; onChange: (headers: Record<string, string>) => void }) {
  // Rows are local state so an in-progress draft row (empty key) survives:
  // deriving rows purely from the headers record made "Add header" rows
  // vanish instantly because toRecord filters empty keys out.
  const [rows, setRows] = useState<KeyValue[]>(() => toRows(headers));

  // Adopt external changes (e.g. opening a saved request) without
  // clobbering drafts: resync only when the incoming record differs from
  // what the current rows would produce.
  useEffect(() => {
    setRows((current) =>
      JSON.stringify(toRecord(current)) === JSON.stringify(headers) ? current : toRows(headers),
    );
  }, [headers]);

  const commit = (next: KeyValue[]) => {
    setRows(next);
    onChange(toRecord(next));
  };

  return (
    <fieldset>
      <legend>Headers</legend>
      {rows.map((row, index) => (
        <div className="key-value-row" key={row.id}>
          <input
            aria-label={`Header ${index + 1} name`}
            value={row.key}
            onChange={(event) => commit(rows.map((item, i) => (i === index ? { ...item, key: event.target.value } : item)))}
          />
          <input
            aria-label={`Header ${index + 1} value`}
            value={row.value}
            onChange={(event) => commit(rows.map((item, i) => (i === index ? { ...item, value: event.target.value } : item)))}
          />
          <button type="button" onClick={() => commit(rows.filter((_, i) => i !== index))}>Remove</button>
        </div>
      ))}
      <button type="button" onClick={() => commit([...rows, { id: newId(), key: '', value: '', enabled: true }])}>
        Add header
      </button>
    </fieldset>
  );
}
