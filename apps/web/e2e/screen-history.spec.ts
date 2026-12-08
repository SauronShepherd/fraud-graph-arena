import { expect, test } from "./fixtures/guarded-page";

import { enterPathsFromRoot, openCase } from "./current-game";

test("public screen URLs reconstruct semantic screens and malformed URLs recover safely", async ({ page }) => {
  await page.goto("/paths");
  await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
  await page.goto("/not-a-screen");
  await expect(page.locator("button.launch-gate__button")).toBeVisible();
  await page.locator("button.launch-gate__button").click();
  await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
});

test("board URL is refresh-safe after the opening comic", async ({ page }) => {
  await enterPathsFromRoot(page);
  await openCase(page, 1, 2);
  await expect(page).toHaveURL(/\/rounds\/[^/]+\/board$/);
  const caseTitle = await page.locator(".board-hud__case h1").textContent();
  await page.reload();
  await expect(page.locator("main.board-shell")).toBeVisible();
  await expect(page.locator(".board-hud__case h1")).toHaveText(caseTitle ?? "");
});
