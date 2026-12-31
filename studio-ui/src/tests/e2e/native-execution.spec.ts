import { test, expect } from '@playwright/test';

test('native execution displays a mocked response', async ({ page }) => {
  await page.route('**/studio/execute', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status_code: 200, headers: { 'content-type': 'application/json' }, body: '{"ok":true}', elapsed_ms: 1, error: null }) }));
  await page.goto('/explorer');
  await page.getByRole('button', { name: 'Send', exact: true }).click();
  await expect(page.getByText('200', { exact: true })).toBeVisible();
});
