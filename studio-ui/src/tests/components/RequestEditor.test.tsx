import '@testing-library/jest-dom/vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { RequestEditor } from '../../components/request/RequestEditor';
import { emptyRequest } from '../../types/request';

describe('RequestEditor', () => {
  it('updates the request URL', () => {
    const onChange = vi.fn();
    render(<RequestEditor request={emptyRequest()} onChange={onChange} />);
    fireEvent.change(screen.getByLabelText('Request URL'), { target: { value: '/health' } });
    expect(onChange).toHaveBeenCalledWith(expect.objectContaining({ url: '/health' }));
  });
});
