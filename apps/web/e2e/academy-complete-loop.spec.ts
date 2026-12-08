import { expect, test } from "./fixtures/guarded-page";

import { openCase, openResolutionLedger, submitFirstEvidence } from "./current-game";

test("Academy completes the real investigation loop from UI to persisted receipt", async ({ page }) => {
  await openCase(page, 0, 2);

  const input = page.getByRole("textbox", { name: "Genie command" });
  const run = page.getByRole("button", { name: "Run Genie command" });
  await page.getByRole("button", { name: "Zingg, 2 coins, 2m" }).click();
  await input.fill("List all records using Zingg");
  await run.click();
  await expect(page.locator(".typewriter-line--zingg")).toBeVisible({ timeout: 30_000 });

  await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
  await input.fill("List all relationships using GraphFrames");
  await run.click();
  await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });

  await submitFirstEvidence(page);
  await expect(page.locator("#resolution-title")).not.toHaveText("");
  await openResolutionLedger(page);
  await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();

  await page.reload();
  await expect(page.locator("#resolution-title")).toBeVisible();
  await openResolutionLedger(page);
  await expect(page.locator(".resolution-ledger li")).not.toHaveCount(0);
});
