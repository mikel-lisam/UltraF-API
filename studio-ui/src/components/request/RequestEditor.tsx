import type { RequestDefinition } from '../../types/request';
import { MethodSelector } from './MethodSelector';
import { UrlInput } from './UrlInput';
import { HeadersEditor } from './HeadersEditor';
import { QueryEditor } from './QueryEditor';
import { PathParameters } from './PathParameters';
import { BodyEditor } from './BodyEditor';
import { AuthEditor } from './AuthEditor';
import { RequestActions } from './RequestActions';

export interface RequestEditorProps { request: RequestDefinition; onChange: (request: RequestDefinition) => void; onSend?: () => void; onSave?: () => void; sending?: boolean; }
export function RequestEditor({ request, onChange, onSend, onSave, sending }: RequestEditorProps) {
  const update = <K extends keyof RequestDefinition>(key: K, value: RequestDefinition[K]) => onChange({ ...request, [key]: value });
  return <section className="request-editor"><div className="request-line"><MethodSelector value={request.method} onChange={(method) => update('method', method)} /><UrlInput value={request.url} onChange={(url) => update('url', url)} /></div><RequestActions onSend={onSend} onSave={onSave} sending={sending} /><HeadersEditor headers={request.headers} onChange={(headers) => update('headers', headers)} /><QueryEditor query={request.query} onChange={(query) => update('query', query)} /><PathParameters parameters={request.pathParameters} onChange={(pathParameters) => update('pathParameters', pathParameters)} /><BodyEditor body={request.body} onChange={(body) => update('body', body)} /><AuthEditor value={request.authentication} onChange={(authentication) => update('authentication', authentication)} /></section>;
}
