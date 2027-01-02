export function PathParameters({ parameters, onChange }: { parameters: Record<string, string>; onChange: (parameters: Record<string, string>) => void }) {
  const text = Object.entries(parameters).map(([key, value]) => `${key}=${value}`).join('\n');

  // Split on the FIRST '=' only: values may legitimately contain '='
  // (tokens, base64 padding, query fragments) and must not be truncated.
  const parse = (value: string): Record<string, string> => {
    const result: Record<string, string> = {};
    for (const line of value.split('\n')) {
      if (!line.trim()) continue;
      const separator = line.indexOf('=');
      if (separator === -1) {
        result[line.trim()] = '';
      } else {
        result[line.slice(0, separator).trim()] = line.slice(separator + 1);
      }
    }
    return result;
  };

  return (
    <label>
      Path parameters{' '}
      <textarea
        aria-label="Path parameters"
        rows={3}
        value={text}
        onChange={(event) => onChange(parse(event.target.value))}
      />
    </label>
  );
}
