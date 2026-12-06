import { expect, test } from "@playwright/test";

test("intro completion uses the centralized fade effect and still reaches the board", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: /click hercule to enter/i }).click();
  await page.getByRole("link", { name: /choose your trench coat/i }).click();
  await page.getByRole("button", { name: /detective academy/i }).click();
  await page.getByRole("article").filter({ hasText: "ACADEMY_001" }).getByRole("button", { name: /open training case/i }).click();
  for (let panel = 0; panel < 3; panel += 1) {
    await page.getByRole("button", { name: /next page/i }).click();
  }
  await page.getByRole("button", { name: /enter the academy/i }).click();
  await expect(page.locator("[data-transition-effect=FADE_TO_BLACK]")).toBeVisible();
  await expect(page.getByRole("heading", { name: /empty evidence board/i })).toBeVisible();
});
