import { useState } from 'react';
import { RequestEditor } from '../components/request/RequestEditor';
import { ResponseViewer } from '../components/response/ResponseViewer';
import { ErrorState } from '../components/common/ErrorState';
import { emptyRequest } from '../types/request';
import { useExecution } from '../hooks/useExecution';

export function ExplorerPage() {
  const [request, setRequest] = useState(emptyRequest());
  const execution = useExecution();
  const send = async () => { await execution.execute(request); };
  return <div className="page"><header className="page-header"><h1>API explorer</h1><p>Build a request and inspect the response.</p></header>{execution.error && <ErrorState error={execution.error} />}<div className="editor-layout"><RequestEditor request={request} onChange={setRequest} onSend={send} sending={execution.loading} /><ResponseViewer response={execution.result} /></div></div>;
}
