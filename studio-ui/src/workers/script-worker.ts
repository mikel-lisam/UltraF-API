export interface ScriptWorkerRequest { id: number; template: string; variables: Record<string, string>; }
export interface ScriptWorkerResponse { id: number; result: string; }

const scope = self as unknown as {
  onmessage: ((event: MessageEvent<ScriptWorkerRequest>) => void) | null;
  postMessage: (message: ScriptWorkerResponse) => void;
};

scope.onmessage = (event) => {
  const { id, template, variables } = event.data;
  const result = template.replace(/\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}/g, (match, key: string) => variables[key] ?? match);
  scope.postMessage({ id, result });
};

export {};
