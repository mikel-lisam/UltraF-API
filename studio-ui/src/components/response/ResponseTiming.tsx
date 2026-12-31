import { formatDuration } from '../../utils/format';

export function ResponseTiming({ durationMs }: { durationMs: number }) {
  return <span className="response-timing">Time: {formatDuration(durationMs)}</span>;
}
