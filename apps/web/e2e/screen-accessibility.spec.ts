import { expect, test } from "./fixtures/guarded-page";
import AxeBuilder from "@axe-core/playwright";

import { enterPathsFromRoot } from "./current-game";

test("production entry and catalogue screens remain keyboard and axe accessible", async ({ page }) => {
  await enterPathsFromRoot(page);
  await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
  await expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.locator("button.selection-hotspot--puppy").focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("button.selection-hotspot--case-1")).toBeVisible();
  await expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await expect(page.locator("button.selection-hotspot--case-1")).toBeEnabled();
});
