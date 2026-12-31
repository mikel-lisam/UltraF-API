import '@testing-library/jest-dom/vitest';
import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { TestBuilder } from '../../components/testing/TestBuilder';
import { emptyRequest } from '../../types/request';

describe('TestBuilder', () => {
  it('renders test fields and assertions', () => {
    render(<TestBuilder test={{ name: 'Health check', request: emptyRequest(), assertions: [{ id: '1', type: 'status', expected: 200, operator: 'equals' }] }} onChange={vi.fn()} />);
    expect(screen.getByDisplayValue('Health check')).toBeInTheDocument();
    expect(screen.getByLabelText('Expected value')).toHaveValue('200');
  });
});
