import { expect, test } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

import { assertNoScroll, openCase } from "./current-game";

test.describe("integrated investigation board", () => {
  for (const viewport of [
    { name: "wide", width: 1440, height: 900 },
    { name: "laptop", width: 1024, height: 768 },
    { name: "portrait", width: 420, height: 900 },
  ]) {
    test(`${viewport.name} preserves the board contract`, async ({ page }) => {
      await page.setViewportSize({ width: viewport.width, height: viewport.height });
      await openCase(page, 0, 1);
      await expect(page.locator(".board-hud__case h1")).toContainText("The Missing 120");
      await expect(page.locator("section.board-graph-region")).toBeVisible();
      await expect(page.locator(".graph-canvas")).toBeVisible();
      await assertNoScroll(page);
      expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
      await page.reload();
      await expect(page.locator("main.board-shell")).toBeVisible();
    });
  }

  test("remains usable when decorative board art fails", async ({ page }) => {
    await page.route("**/assets/board/**", (route) => route.fulfill({ status: 404, body: "missing" }));
    await openCase(page, 0, 1);
    await expect(page.locator("section.board-graph-region")).toBeVisible();
    await expect(page.locator(".graph-canvas")).toBeVisible();
  });

  test("supports the populated graph investigation contract", async ({ page }) => {
    await openCase(page, 0, 2);
    await expect(page.locator(".graph-canvas")).toBeVisible();
    await expect(page.getByText(/Select a node or relationship/i)).toBeVisible();
    await page.getByRole("button", { name: "Grid layout" }).click();
    await page.getByRole("button", { name: "Circle layout" }).click();
    await assertNoScroll(page);
  });
});
