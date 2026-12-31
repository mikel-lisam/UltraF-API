export function QueryEditor({ query, onChange }: { query: Record<string, string>; onChange: (query: Record<string, string>) => void }) {
  const entries = Object.entries(query);
  const update = (next: Record<string, string>) => onChange(next);
  return <fieldset><legend>Query parameters</legend>{entries.map(([key, value], index) => <div className="key-value-row" key={key}><input aria-label={`Query ${index + 1} name`} value={key} onChange={(event) => { const next = Object.fromEntries(entries.map(([k, v], i) => i === index ? [event.target.value, v] : [k, v])); update(next); }} /><input aria-label={`Query ${index + 1} value`} value={value} onChange={(event) => update({ ...query, [key]: event.target.value })} /><button type="button" onClick={() => { const next = { ...query }; delete next[key]; update(next); }}>Remove</button></div>)}<button type="button" onClick={() => update({ ...query, [`param${entries.length + 1}`]: '' })}>Add parameter</button></fieldset>;
}
