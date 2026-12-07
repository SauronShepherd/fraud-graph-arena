import { expect, test } from "@playwright/test";

import { assertNoScroll, openCase, openResolutionLedger, openToolSection, submitFirstEvidence } from "./current-game";

test("a novice can recover from a wrong URL and still close a case", async ({ page }) => {
  test.setTimeout(90_000);
  const pageErrors: string[] = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));

  await page.goto("/this-route-does-not-exist");
  await expect(page.locator("button.launch-gate__button")).toBeVisible();
  await page.locator("button.launch-gate__button").click();
  await page.getByRole("link", { name: /choose your trench coat/i }).click();

  await openCase(page, 1, 1);
  await assertNoScroll(page);
  const screenshot = await page.screenshot({ animations: "disabled" });
  expect(screenshot.byteLength).toBeGreaterThan(10_000);

  await openToolSection(page, "GraphFrames desk");
  await page.getByRole("button", { name: "Run graph analysis" }).click();
  await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });

  await submitFirstEvidence(page);
  await expect(page.locator("#resolution-title")).toBeVisible();
  await openResolutionLedger(page);
  await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();
  expect(pageErrors).toEqual([]);
});
