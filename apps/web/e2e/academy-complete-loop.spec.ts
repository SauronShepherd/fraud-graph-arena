import { expect, test } from "@playwright/test";

import { openCase, openResolutionLedger, openToolSection, submitFirstEvidence } from "./current-game";

test("Academy completes the real investigation loop from UI to persisted receipt", async ({ page }) => {
  await openCase(page, 0, 2);

  await openToolSection(page, "Zingg identity desk");
  await page.getByRole("button", { name: "Run identity analysis" }).click();
  await expect(page.locator(".typewriter-line--zingg")).toBeVisible({ timeout: 30_000 });

  await openToolSection(page, "GraphFrames desk");
  await page.getByRole("button", { name: "Run graph analysis" }).click();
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
