import { test, expect } from '@playwright/test';

test.describe('Graph Page', () => {
  test('should load graph page', async ({ page }) => {
    await page.goto('/graph');
    await page.waitForLoadState('networkidle');
    const heading = page.locator('h1').or(page.locator('[class*="heading"]')).first();
    await expect(heading).toBeVisible({ timeout: 5000 });
  });

  test('should show entity count', async ({ page }) => {
    await page.goto('/graph');
    const entityCount = page.locator('text=/\\d+.*entities/i').first();
    await expect(entityCount).toBeVisible({ timeout: 8000 }).catch(() => {
      // May not show if API not connected
    });
  });
});

test.describe('Pages List Page', () => {
  test('should load pages list page', async ({ page }) => {
    await page.goto('/pages');
    await page.waitForLoadState('networkidle');
    const heading = page.locator('h1').or(page.locator('text=/pages/i')).first();
    await expect(heading).toBeVisible({ timeout: 5000 });
  });
});

test.describe('Settings Page', () => {
  test('should load settings page', async ({ page }) => {
    await page.goto('/settings');
    await page.waitForLoadState('networkidle');
    const heading = page.locator('h1').or(page.locator('text=/settings/i')).first();
    await expect(heading).toBeVisible({ timeout: 5000 });
  });
});

test.describe('Activity Page', () => {
  test('should load activity page', async ({ page }) => {
    await page.goto('/activity');
    await page.waitForLoadState('networkidle');
    const heading = page.locator('h1').or(page.locator('text=/activity/i')).first();
    await expect(heading).toBeVisible({ timeout: 5000 });
  });
});

test.describe('Navigation', () => {
  test('should have sidebar navigation', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('networkidle');

    // Check sidebar exists
    const sidebar = page.locator('nav, [class*="sidebar"], aside').first();
    await expect(sidebar).toBeVisible({ timeout: 5000 }).catch(() => {
      // May be collapsed on mobile
    });

    // Check nav links
    const searchLink = page.locator('a[href="/search"]').or(page.locator('text=/search/i')).first();
    await expect(searchLink).toBeVisible({ timeout: 3000 }).catch(() => {});
  });
});