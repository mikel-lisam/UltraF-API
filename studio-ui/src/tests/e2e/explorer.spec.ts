import { test, expect } from './fixtures';

test('explorer renders a request editor', async ({ page }) => {
  await page.goto('/explorer');
  await expect(page.getByRole('heading', { name: 'API explorer' })).toBeVisible();
  await expect(page.getByLabel('Request URL')).toBeVisible();
});
