import '@testing-library/jest-dom/vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AuthProvider, useAuth } from '../../features/auth/auth-context';
import { clearAuth, getAuth, saveAuth } from '../../services/auth-service';
import { LoginPage } from '../../pages/LoginPage';

function AuthProbe() {
  const { authenticated } = useAuth();
  return <span data-testid="authed">{String(authenticated)}</span>;
}

describe('auth service', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    clearAuth();
  });

  it('persists and clears credentials', () => {
    expect(getAuth()).toBeNull();
    saveAuth({ accessToken: 'tok', csrfToken: 'csrf' });
    expect(getAuth()).toEqual({ accessToken: 'tok', csrfToken: 'csrf' });
    clearAuth();
    expect(getAuth()).toBeNull();
  });
});

describe('login flow', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  afterEach(() => {
    clearAuth();
    vi.restoreAllMocks();
  });

  it('logs in through the form and stores tokens', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      text: async () => JSON.stringify({ access_token: 'tok', token_type: 'bearer', csrf_token: 'csrf' }),
    });
    vi.stubGlobal('fetch', fetchMock);

    render(
      <AuthProvider>
        <LoginPage />
        <AuthProbe />
      </AuthProvider>,
    );

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'admin' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'secret' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    await screen.findByTestId('authed');
    expect(getAuth()).toEqual({ accessToken: 'tok', csrfToken: 'csrf' });
    expect(fetchMock).toHaveBeenCalledWith(
      '/studio/auth/token',
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('shows an error when login is rejected', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        text: async () => JSON.stringify({ detail: 'Invalid credentials' }),
      }),
    );

    render(
      <AuthProvider>
        <LoginPage />
      </AuthProvider>,
    );

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'admin' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'wrong' } });
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    expect(await screen.findByText('Invalid credentials')).toBeInTheDocument();
    expect(getAuth()).toBeNull();
  });
});
