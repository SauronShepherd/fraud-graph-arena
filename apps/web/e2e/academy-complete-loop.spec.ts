import { expect, test } from "@playwright/test";

test("Academy completes the real investigation loop from UI to persisted receipt", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: /click hercule to enter/i }).click();
  await page.getByRole("link", { name: /choose your trench coat/i }).click();
  await page.getByRole("button", { name: /detective academy/i }).click();
  await page.getByRole("article").filter({ hasText: "ACADEMY_T02" }).getByRole("button", { name: /open training case/i }).click();
  for (let panel = 0; panel < 3; panel += 1) {
    await page.getByRole("button", { name: /next page/i }).click();
  }
  await page.getByRole("button", { name: /enter the academy/i }).click();

  await expect(page.getByRole("heading", { name: "The Circular Collar" })).toBeVisible();
  await page.locator("details.graph-semantic summary").click();
  await page.getByRole("button", { name: "Cipher Corgi (T2-P-CIPHER-A)" }).click();
  await page.getByRole("button", { name: "Run identity analysis" }).click();
  await expect(page.getByRole("heading", { name: "Strict identity observations" })).toBeVisible();
  await page.getByRole("button", { name: "Run graph analysis", exact: true }).click();
  await expect(page.locator(".graph-analytics-results")).toBeVisible();

  await page.getByRole("checkbox", { name: "Cipher Corgi T2-P-CIPHER-A", exact: true }).check();
  await page.getByRole("checkbox", { name: "C. Corgi T2-P-CIPHER-B", exact: true }).check();
  const claims = page.locator('fieldset.case-submission-form > div:nth-of-type(2) input[type="checkbox"]');
  await expect(claims.first()).toBeVisible();
  const claimCount = await claims.count();
  expect(claimCount).toBeGreaterThan(0);
  for (let claimIndex = 0; claimIndex < claimCount; claimIndex += 1) {
    await claims.nth(claimIndex).check();
  }
  await page.getByRole("button", { name: "Submit investigation" }).click();
  await expect(page).toHaveURL(/\/resolution$/);
  await expect(page.getByRole("heading", { name: "Clean Collar" })).toBeVisible();
  await expect(page.getByText("Credits left").locator("..").getByText("3", { exact: true })).toBeVisible();

  await page.reload();
  await expect(page.getByRole("heading", { name: "Clean Collar" })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();
  await expect(page.locator(".resolution-ledger li")).not.toHaveCount(0);
});
