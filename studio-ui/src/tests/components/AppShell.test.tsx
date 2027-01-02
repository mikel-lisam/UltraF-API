import '@testing-library/jest-dom/vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AppShell } from '../../components/layout/AppShell';

async function renderShell() {
  const result = render(
    <MemoryRouter>
      <AppShell>
        <p>Page content</p>
      </AppShell>
    </MemoryRouter>,
  );
  // Let Topbar's health check settle inside act() before interacting.
  await screen.findByText('Connected');
  return result;
}

describe('AppShell responsive navigation', () => {
  beforeEach(() => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => ({ ok: true })),
    );
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('opens the drawer from the topbar and closes it from the overlay', async () => {
    const { container } = await renderShell();
    const sidebar = screen.getByLabelText('Main navigation');

    expect(sidebar).not.toHaveClass('sidebar-mobile-open');
    fireEvent.click(screen.getByRole('button', { name: 'Open navigation' }));

    expect(sidebar).toHaveClass('sidebar-mobile-open');
    expect(container.querySelector('.mobile-nav-btn')).toHaveAttribute(
      'aria-expanded',
      'true',
    );

    fireEvent.click(container.querySelector('.sidebar-overlay') as HTMLElement);
    expect(sidebar).not.toHaveClass('sidebar-mobile-open');
    expect(container.querySelector('.sidebar-overlay')).not.toBeInTheDocument();
  });

  it('closes the drawer after navigating and with Escape', async () => {
    await renderShell();
    const sidebar = screen.getByLabelText('Main navigation');

    fireEvent.click(screen.getByRole('button', { name: 'Open navigation' }));
    fireEvent.click(screen.getByRole('link', { name: 'API Client' }));
    expect(sidebar).not.toHaveClass('sidebar-mobile-open');

    fireEvent.click(screen.getByRole('button', { name: 'Open navigation' }));
    expect(sidebar).toHaveClass('sidebar-mobile-open');
    fireEvent.keyDown(window, { key: 'Escape' });
    expect(sidebar).not.toHaveClass('sidebar-mobile-open');
  });
});
