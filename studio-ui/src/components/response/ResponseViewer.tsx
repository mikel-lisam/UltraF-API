import type { ExecutionResult, StudioResponse } from '../../types/response';
import { ResponseBody } from './ResponseBody';
import { ResponseHeaders } from './ResponseHeaders';
import { ResponseCookies } from './ResponseCookies';
import { ResponseMetadata } from './ResponseMetadata';

function normalize(response: StudioResponse | ExecutionResult): StudioResponse {
  if ('status' in response) return response;
  let body: unknown = response.body;
  try { body = JSON.parse(response.body); } catch { /* plain text */ }
  return { status: response.status_code, headers: response.headers, body, text: response.body, durationMs: response.elapsed_ms, sizeBytes: new Blob([response.body]).size, cookies: {} };
}

export function ResponseViewer({ response }: { response: StudioResponse | ExecutionResult | null }) {
  if (!response) return <div className="empty-state"><p>Send a request to see the response.</p></div>;
  const value = normalize(response);
  return <section className="response-viewer"><ResponseMetadata status={value.status} durationMs={value.durationMs} sizeBytes={value.sizeBytes} /><ResponseBody body={value.body} contentType={value.headers['content-type'] ?? ''} /><ResponseHeaders headers={value.headers} /><ResponseCookies cookies={value.cookies} /></section>;
}
