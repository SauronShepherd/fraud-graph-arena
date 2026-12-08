import { expect, test } from "./fixtures/guarded-page";

test("the opening comic can be skipped cleanly and reaches the board", async ({ page }) => {
  await page.goto("/paths");
  await page.locator("button.selection-hotspot--detective-academy").click();
  await page.locator("button.selection-hotspot--case-1").click();
  await expect(page.getByText("Press Escape to skip the comic.")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
  await expect(page).toHaveURL(/\/rounds\/[^/]+\/board$/);
});
