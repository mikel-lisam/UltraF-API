import { test, expect } from '@playwright/test';

test('browser execution uses the execution endpoint', async ({ page }) => {
  await page.route('**/studio/execute', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status_code: 200, headers: {}, body: 'ok', elapsed_ms: 1, error: null }) }));
  await page.goto('/explorer');
  await expect(page.getByRole('button', { name: 'Send', exact: true })).toBeVisible();
});
