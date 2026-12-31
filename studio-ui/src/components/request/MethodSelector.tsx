import type { HttpMethod } from '../../types/request';

const methods: HttpMethod[] = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS'];
export function MethodSelector({ value, onChange }: { value: HttpMethod; onChange: (method: HttpMethod) => void }) {
  return <label>Method <select aria-label="HTTP method" value={value} onChange={(event) => onChange(event.target.value as HttpMethod)}>{methods.map((method) => <option key={method}>{method}</option>)}</select></label>;
}
