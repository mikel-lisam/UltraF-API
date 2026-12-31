export function VariableExtractor({ variables, onChange }: { variables: Record<string, string>; onChange: (variables: Record<string, string>) => void }) {
  return <label>Variables <textarea aria-label="Test variables" value={Object.entries(variables).map(([key, value]) => `${key}=${value}`).join('\n')} onChange={(event) => onChange(Object.fromEntries(event.target.value.split('\n').filter(Boolean).map((line) => line.split('=', 2))))} /></label>;
}
