import { useEffect, useState } from 'react';
import { isValidJson } from '../../utils/validation';

export function BodyEditor({ body, onChange }: { body: unknown; onChange: (body: unknown) => void }) {
  const initial = typeof body === 'string' ? body : body === undefined ? '' : JSON.stringify(body, null, 2);
  const [text, setText] = useState(initial);

  // Resync when the parent loads a different body (e.g. opening a saved
  // request) — but not when the change merely echoes our own edit back
  // with different formatting, which would reformat under the cursor.
  useEffect(() => {
    setText((current) => {
      if (current === initial) return current;
      try {
        if (JSON.stringify(JSON.parse(current)) === JSON.stringify(body)) return current;
      } catch {
        /* plain-text body — fall through to the resync below */
      }
      return initial;
    });
  }, [body, initial]);

  const update = (value: string) => {
    setText(value);
    if (!value) {
      onChange(undefined);
      return;
    }
    try {
      onChange(JSON.parse(value));
    } catch {
      onChange(value);
    }
  };

  return (
    <label>
      Body{' '}
      <textarea aria-label="Request body" rows={8} value={text} onChange={(event) => update(event.target.value)} />
      {text && !isValidJson(text) && <small>Plain text body</small>}
    </label>
  );
}
