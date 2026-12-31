export function ResponseCookies({ cookies = {} }: { cookies?: Record<string, string> }) {
  const entries = Object.entries(cookies);
  return <div><h3>Cookies</h3>{entries.length ? <ul>{entries.map(([key, value]) => <li key={key}>{key}={value}</li>)}</ul> : <p>No cookies</p>}</div>;
}
