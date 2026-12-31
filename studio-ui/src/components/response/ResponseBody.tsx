import { JsonViewer } from '../common/JsonViewer';

export function ResponseBody({ body, contentType = '' }: { body: unknown; contentType?: string }) {
  const isJson = contentType.includes('json') || (body !== null && typeof body === 'object');
  return isJson ? <JsonViewer value={body} /> : <pre className="response-body">{typeof body === 'string' ? body : JSON.stringify(body, null, 2)}</pre>;
}
