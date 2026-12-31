import { test, expect } from '@playwright/test';

test('environments page renders', async ({ page }) => {
  await page.route('**/studio/environments', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: '[]' }));
  await page.goto('/environments');
  await expect(page.getByRole('heading', { name: 'Environments', exact: true })).toBeVisible();
});
