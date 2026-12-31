export interface CodeEditorProps { value: string; onChange: (value: string) => void; language?: string; label?: string; rows?: number; readOnly?: boolean; }
export function CodeEditor({ value, onChange, language = 'json', label = 'Code editor', rows = 12, readOnly = false }: CodeEditorProps) {
  return <label className="code-editor"><span className="sr-only">{label} ({language})</span><textarea value={value} rows={rows} readOnly={readOnly} spellCheck={false} onChange={(event) => onChange(event.target.value)} /></label>;
}
