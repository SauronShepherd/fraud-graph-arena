import { expect, test } from "./fixtures/guarded-page";

import { assertNoScroll, openCase, openResolutionLedger, submitFirstEvidence } from "./current-game";

test("a novice can recover from a wrong URL and still close a case", async ({ page }) => {
  test.setTimeout(90_000);
  const pageErrors: string[] = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));

  await page.goto("/this-route-does-not-exist");
  await expect(page.locator("button.launch-gate__button")).toBeVisible();
  await page.locator("button.launch-gate__button").click();
  await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();

  await openCase(page, 1, 1);
  await assertNoScroll(page);
  const screenshot = await page.screenshot({ animations: "disabled" });
  expect(screenshot.byteLength).toBeGreaterThan(10_000);

  await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
  await page.getByRole("textbox", { name: "Genie command" }).fill("List all relationships using GraphFrames");
  await page.getByRole("button", { name: "Run Genie command" }).click();
  await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });

  await submitFirstEvidence(page);
  await expect(page.locator("#resolution-title")).toBeVisible();
  await openResolutionLedger(page);
  await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();
  expect(pageErrors).toEqual([]);
});
