import { expect, test } from "./fixtures/guarded-page";

import { enterPathsFromRoot } from "./current-game";

test("the Academy walking skeleton preserves board context across refresh", async ({ page }) => {
  await enterPathsFromRoot(page);
  await expect(page.locator("button.selection-hotspot--puppy")).toBeEnabled();
  await page.locator("button.selection-hotspot--detective-academy").click();
  await expect(page.locator("button.selection-hotspot--case-1")).toBeVisible();
  await page.locator("button.selection-hotspot--case-1").click();
  await expect(page.getByText("Press Escape to skip the comic.")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page).toHaveURL(/\/rounds\/[^/]+\/board$/);
  await expect(page.locator("main.board-shell")).toBeVisible();

  const caseTitle = await page.locator(".board-hud__case h1").textContent();
  await page.reload();
  await expect(page.locator("main.board-shell")).toBeVisible();
  await expect(page.locator(".board-hud__case h1")).toHaveText(caseTitle ?? "");
});
