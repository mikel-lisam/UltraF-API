import { useState } from 'react';
import { isValidJson } from '../../utils/validation';

export function BodyEditor({ body, onChange }: { body: unknown; onChange: (body: unknown) => void }) {
  const initial = typeof body === 'string' ? body : body === undefined ? '' : JSON.stringify(body, null, 2);
  const [text, setText] = useState(initial);
  const update = (value: string) => {
    setText(value);
    if (!value) { onChange(undefined); return; }
    try { onChange(JSON.parse(value)); } catch { onChange(value); }
  };
  return <label>Body <textarea aria-label="Request body" rows={8} value={text} onChange={(event) => update(event.target.value)} />{text && !isValidJson(text) && <small>Plain text body</small>}</label>;
}
