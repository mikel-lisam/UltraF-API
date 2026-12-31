import { useState } from 'react';
import { maskSecret } from '../../services/secret-redaction';

export function SecretField({ value, onChange, label = 'Secret' }: { value: string; onChange: (value: string) => void; label?: string }) {
  const [visible, setVisible] = useState(false);
  return <label>{label}<div className="secret-field"><input aria-label={label} type={visible ? 'text' : 'password'} value={value} onChange={(event) => onChange(event.target.value)} /><button type="button" onClick={() => setVisible((current) => !current)}>{visible ? 'Hide' : 'Show'}</button></div><small>{maskSecret(value)}</small></label>;
}
