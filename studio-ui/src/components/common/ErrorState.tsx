import { errorMessage } from '../../utils/errors';

export interface ErrorStateProps { error: unknown; onRetry?: () => void; }
export function ErrorState({ error, onRetry }: ErrorStateProps) {
  return <section role="alert" className="error-state"><h2>Something went wrong</h2><p>{errorMessage(error)}</p>{onRetry && <button onClick={onRetry}>Try again</button>}</section>;
}
