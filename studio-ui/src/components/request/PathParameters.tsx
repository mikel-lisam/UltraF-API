export function PathParameters({ parameters, onChange }: { parameters: Record<string, string>; onChange: (parameters: Record<string, string>) => void }) {
  return <label>Path parameters <textarea aria-label="Path parameters" value={Object.entries(parameters).map(([key, value]) => `${key}=${value}`).join('\n')} onChange={(event) => onChange(Object.fromEntries(event.target.value.split('\n').filter(Boolean).map((line) => line.split('=', 2))))} /></label>;
}
