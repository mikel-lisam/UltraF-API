import { formatJson } from '../../utils/format';

export function JsonViewer({ value }: { value: unknown }) {
  return <pre className="json-viewer" data-testid="json-viewer">{formatJson(value)}</pre>;
}
