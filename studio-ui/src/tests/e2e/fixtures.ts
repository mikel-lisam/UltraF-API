import { test as base, expect } from '@playwright/test';

/**
 * The app boots by asking the backend whether authentication is required
 * (/studio/settings) and several pages fetch list endpoints on mount.
 * Without a backend those calls fail and the login screen stays up, which
 * made every spec fail in CI.  These fixtures mock the bootstrap surface
 * (auth disabled, empty lists) before each test; specs may register more
 * specific routes (e.g. /studio/execute) which take precedence.
 */
const SETTINGS = {
  enabled: true,
  authentication_required: false,
  browser_execution_enabled: false,
  native_execution_enabled: true,
  csrf_enabled: true,
  max_history: 1000,
  max_response_bytes: 1048576,
  max_execution_seconds: 30,
  host: '127.0.0.1',
  port: 8000,
  allowed_origins: [],
  allowed_origin_patterns: [],
  storage_path: ':memory:',
};

const EMPTY_LISTS = ['collections', 'environments', 'tests', 'runs', 'history', 'logs', 'routes'];

export const test = base.extend<{ studioBootstrap: void }>({
  studioBootstrap: [
    async ({ page }, use) => {
      await page.route('**/studio/settings', (route) =>
        route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(SETTINGS) }),
      );
      await page.route('**/studio/health', (route) =>
        route.fulfill({
          status: 200,
          contentType: 'application/json',
          body: JSON.stringify({ status: 'ok' }),
        }),
      );
      await page.route('**/studio/openapi.json', (route) =>
        route.fulfill({ status: 200, contentType: 'application/json', body: '{}' }),
      );
      for (const name of EMPTY_LISTS) {
        await page.route(`**/studio/${name}*`, (route) =>
          route.fulfill({ status: 200, contentType: 'application/json', body: '[]' }),
        );
      }
      await use();
    },
    { auto: true },
  ],
});

export { expect };
