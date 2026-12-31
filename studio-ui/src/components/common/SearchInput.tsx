export interface SearchInputProps { value: string; onChange: (value: string) => void; placeholder?: string; label?: string; }
export function SearchInput({ value, onChange, placeholder = 'Search…', label = 'Search' }: SearchInputProps) {
  return <label className="search-input"><span className="sr-only">{label}</span><input type="search" value={value} placeholder={placeholder} onChange={(event) => onChange(event.target.value)} /></label>;
}
