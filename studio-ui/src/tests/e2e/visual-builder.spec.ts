import { test, expect } from './fixtures';

test('visual builder adds a step', async ({ page }) => {
  await page.goto('/visual-builder');
  await page.getByRole('button', { name: 'Add step' }).click();
  await expect(page.getByLabel('Name')).toHaveValue('Step 1');
});
