export function AccessWarning({ message = 'Your Studio workspace is not publicly accessible.' }: { message?: string }) {
  return <aside role="note" className="access-warning">{message}</aside>;
}
