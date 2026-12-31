export function StatusBadge({ status }: { status: number | string }) {
  const numeric = typeof status === 'number' ? status : Number(status);
  const kind = typeof status === 'string' ? status.toLowerCase() : numeric >= 500 ? 'error' : numeric >= 400 ? 'warning' : numeric >= 300 ? 'redirect' : 'success';
  return <span className={`status-badge ${kind}`}>{status}</span>;
}
