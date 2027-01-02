import { useCallback, useState } from 'react';
import type { RequestDefinition } from '../../types/request';
import type { ExecutionResult } from '../../types/response';
import { errorMessage } from '../../utils/errors';
import { executeRequest, type ExecutionMode } from './execution-api';

export function useExecutionStore() {
  const [result, setResult] = useState<ExecutionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const execute = useCallback(async (request: RequestDefinition, mode: ExecutionMode = 'native', environmentId?: string) => {
    setLoading(true); setError(null);
    try { const response = await executeRequest(request, mode, environmentId); setResult(response); return response; }
    catch (cause) { setError(errorMessage(cause)); return null; }
    finally { setLoading(false); }
  }, []);
  return { result, loading, error, execute, clear: () => { setResult(null); setError(null); } };
}
