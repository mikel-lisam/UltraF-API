import { formatBytes } from '../../utils/format';
import { StatusBadge } from '../common/StatusBadge';
import { ResponseTiming } from './ResponseTiming';

export function ResponseMetadata({ status, durationMs, sizeBytes }: { status: number; durationMs: number; sizeBytes: number }) {
  return <div className="response-metadata"><StatusBadge status={status} /><ResponseTiming durationMs={durationMs} /><span>{formatBytes(sizeBytes)}</span></div>;
}
