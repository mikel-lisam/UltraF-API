import '@testing-library/jest-dom/vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AuthProvider, useAuth } from '../../features/auth/auth-context';
import { clearAuth, getAuth, saveAuth } from '../../services/auth-service';
import { MemoryRouter } from 'react-router-dom';
import { LoginPage } from '../../pages/LoginPage';

function AuthProbe() {
  const { authenticated } = useAuth();
  return <span data-testid="authed">{String(authenticated)}</span>;
}

/** Routes requests by URL so the settings call and auth call are mocked separately. */
function mockFetch(routes: Record<string, { status: number; body: unknown }>) {
  const fetchMock = vi.fn().mockImplementation((url: string) => {
    const route = routes[url];
    const status = route?.status ?? 200;
    const body = route?.body ?? {};
    return Promise.resolve({
      ok: status >= 200 && status < 300,
      status,
      text: async () => JSON.stringify(body),
    });
  });
  vi.stubGlobal('fetch', fetchMock);
  return fetchMock;
}

const SETTINGS_AUTH_REQUIRED = { '/studio/settings': { status: 200, body: { authentication_required: true } } };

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
    const fetchMock = mockFetch({
      ...SETTINGS_AUTH_REQUIRED,
      '/studio/auth/token': {
        status: 200,
        body: { access_token: 'tok', token_type: 'bearer', csrf_token: 'csrf' },
      },
    });

    render(
      <AuthProvider>
        <LoginPage />
        <AuthProbe />
      </AuthProvider>,
    );

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'admin' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'secret' } }
    );
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    await screen.findByTestId('authed');
    expect(getAuth()).toEqual({ accessToken: 'tok', csrfToken: 'csrf' });
    expect(fetchMock).toHaveBeenCalledWith(
      '/studio/auth/token',
      expect.objectContaining({ method: 'POST' }),
    );
  });

  it('shows an error when login is rejected', async () => {
    mockFetch({
      ...SETTINGS_AUTH_REQUIRED,
      '/studio/auth/token': { status: 401, body: { detail: 'Invalid credentials' } },
    });

    render(
      <AuthProvider>
        <LoginPage />
      </AuthProvider>,
    );

    fireEvent.change(screen.getByLabelText('Username'), { target: { value: 'admin' } });
    fireEvent.change(screen.getByLabelText('Password'), { target: { value: 'wrong' } }
    );
    fireEvent.click(screen.getByRole('button', { name: 'Sign in' }));

    expect(await screen.findByText('Invalid credentials')).toBeInTheDocument();
    expect(getAuth()).toBeNull();
  });

  it('skips the login screen when the backend disables authentication', async () => {
    mockFetch({
      '/studio/settings': { status: 200, body: { authentication_required: false } },
    });

    // Render the real App so the login gate logic is exercised end to end.
    const App = (await import('../../App')).default;
    await act(async () => {
      render(
        <AuthProvider>
          <MemoryRouter>
            <App />
          </MemoryRouter>
        </AuthProvider>,
      );
    });

    // Wait for the async settings check to settle, then confirm the login
    // form is not shown and the Studio shell renders instead.
    await waitFor(() => {
      expect(screen.queryByRole('button', { name: 'Sign in' })).not.toBeInTheDocument();
    });
  });
});
