export function ResponseHeaders({ headers }: { headers: Record<string, string> }) {
  return <div><h3>Headers</h3><dl>{Object.entries(headers).map(([key, value]) => <div key={key}><dt>{key}</dt><dd>{value}</dd></div>)}</dl></div>;
}
