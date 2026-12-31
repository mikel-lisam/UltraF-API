import { test, expect } from '@playwright/test';

test('collections page renders', async ({ page }) => {
  await page.route('**/studio/collections', (route) => route.fulfill({ status: 200, contentType: 'application/json', body: '[]' }));
  await page.goto('/collections');
  await expect(page.getByRole('heading', { name: 'Collections' })).toBeVisible();
});
