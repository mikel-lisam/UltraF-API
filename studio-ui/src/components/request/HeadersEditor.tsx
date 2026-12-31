import type { KeyValue } from '../../types/request';

function toRows(headers: Record<string, string>): KeyValue[] { return Object.entries(headers).map(([key, value], index) => ({ id: String(index), key, value, enabled: true })); }
function toRecord(rows: KeyValue[]): Record<string, string> { return Object.fromEntries(rows.filter((row) => row.enabled && row.key).map((row) => [row.key, row.value])); }

export function HeadersEditor({ headers, onChange }: { headers: Record<string, string>; onChange: (headers: Record<string, string>) => void }) {
  const rows = toRows(headers);
  const update = (next: KeyValue[]) => onChange(toRecord(next));
  return <fieldset><legend>Headers</legend>{rows.map((row, index) => <div className="key-value-row" key={row.id}><input aria-label={`Header ${index + 1} name`} value={row.key} onChange={(event) => update(rows.map((item, i) => i === index ? { ...item, key: event.target.value } : item))} /><input aria-label={`Header ${index + 1} value`} value={row.value} onChange={(event) => update(rows.map((item, i) => i === index ? { ...item, value: event.target.value } : item))} /><button type="button" onClick={() => update(rows.filter((_, i) => i !== index))}>Remove</button></div>)}<button type="button" onClick={() => update([...rows, { id: crypto.randomUUID(), key: '', value: '', enabled: true }])}>Add header</button></fieldset>;
}
