export interface TestWorkerRequest { id: number; status: number; expected: number; body: string; }
export interface TestWorkerResponse { id: number; passed: boolean; error?: string; }

const scope = self as unknown as {
  onmessage: ((event: MessageEvent<TestWorkerRequest>) => void) | null;
  postMessage: (message: TestWorkerResponse) => void;
};

scope.onmessage = (event) => {
  const { id, status, expected, body } = event.data;
  let error: string | undefined;
  if (status !== expected) error = `Expected status ${expected}, received ${status}`;
  try { JSON.parse(body); } catch { error = 'Response body is not valid JSON'; }
  scope.postMessage({ id, passed: !error, error });
};

export {};
