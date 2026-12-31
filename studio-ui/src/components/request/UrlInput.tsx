export function UrlInput({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  return <label className="url-input">URL <input aria-label="Request URL" value={value} placeholder="/api/resource" onChange={(event) => onChange(event.target.value)} /></label>;
}
