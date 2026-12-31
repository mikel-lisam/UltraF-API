export interface ConfirmDialogProps {
  open: boolean; title: string; message: string; confirmLabel?: string;
  onConfirm: () => void; onCancel: () => void;
}
export function ConfirmDialog({ open, title, message, confirmLabel = 'Confirm', onConfirm, onCancel }: ConfirmDialogProps) {
  if (!open) return null;
  return <div className="dialog-backdrop" role="presentation"><div role="dialog" aria-modal="true" aria-labelledby="confirm-title" className="dialog">
    <h2 id="confirm-title">{title}</h2><p>{message}</p><div className="button-row"><button onClick={onCancel}>Cancel</button><button className="danger" onClick={onConfirm}>{confirmLabel}</button></div>
  </div></div>;
}
