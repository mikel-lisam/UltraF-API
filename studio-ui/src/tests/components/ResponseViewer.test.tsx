import '@testing-library/jest-dom/vitest';
import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ResponseViewer } from '../../components/response/ResponseViewer';

describe('ResponseViewer', () => {
  it('renders a JSON response', () => {
    render(<ResponseViewer response={{ status: 200, headers: { 'content-type': 'application/json' }, body: { ok: true }, text: '{"ok":true}', durationMs: 2, sizeBytes: 11 }} />);
    expect(screen.getByText('200')).toBeInTheDocument();
    expect(screen.getByTestId('json-viewer')).toHaveTextContent('ok');
  });
  it('renders an empty state', () => {
    render(<ResponseViewer response={null} />);
    expect(screen.getByText(/Send a request/)).toBeInTheDocument();
  });
});
