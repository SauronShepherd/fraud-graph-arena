import { expect, test, type Page } from "@playwright/test";

const paths = [
  { name: /detective academy/i, caseId: "ACADEMY_T01", open: /open training case/i },
  { name: /detective academy/i, caseId: "ACADEMY_T02", open: /open training case/i },
  { name: /detective academy/i, caseId: "ACADEMY_T03", open: /open training case/i },
  { name: /puppy/i, caseId: "BISCUIT_RELIEF", open: /open case file/i },
  { name: /puppy/i, caseId: "CEO_BARKED_TWICE", open: /open case file/i },
  { name: /puppy/i, caseId: "MADDOG", open: /open case file/i },
  { name: /adult dog/i, caseId: "BONE_LEDGER", open: /open case file/i },
  { name: /adult dog/i, caseId: "DOWNLINE", open: /open case file/i },
  { name: /adult dog/i, caseId: "GOLDEN_HYDRANT", open: /open case file/i },
  { name: /adult dog/i, caseId: "PHANTOM_VET", open: /open case file/i },
  { name: /senior dog/i, caseId: "CRYPTO_KENNEL_LONG_CON", open: /open case file/i },
  { name: /senior dog/i, caseId: "LOVE_LEASHES_OFFSHORE", open: /open case file/i },
  { name: /senior dog/i, caseId: "PANAMA_PAWPERS", open: /open case file/i },
];

const UI_TIMEOUT = 30_000;

async function completePath(page: Page, path: (typeof paths)[number]) {
  await page.goto("/paths");
  await page.getByRole("button", { name: path.name }).click();
  const caseCard = page.locator(".case-card").filter({ hasText: path.caseId });
  await expect(caseCard).toBeVisible();
  await caseCard.getByRole("button", { name: path.open }).click();

  // Legacy case media can contain more than one opening panel. A real player
  // must reach the final panel before the board-entry action is available.
  const openingProgress = page.locator("main.comic-shell > p.comic-progress");
  await expect(openingProgress).toBeVisible();
  const progressText = await openingProgress.textContent();
  const openingPages = Number(progressText?.match(/of\s+(\d+)/i)?.[1] ?? 1);
  for (let pageIndex = 1; pageIndex < openingPages; pageIndex += 1) {
    await page.getByRole("button", { name: "Next page" }).click();
  }
  await page.getByRole("button", { name: /enter the (academy|case board)/i }).click();
  await expect(page.getByRole("heading", { name: /evidence graph/i })).toBeVisible({ timeout: UI_TIMEOUT });

  const identityButton = page.getByRole("button", { name: "Run identity analysis" });
  if (await identityButton.count()) {
    await identityButton.click();
    await expect(page.getByText(/Analysis:/).first()).toBeVisible({ timeout: UI_TIMEOUT });
  }
  const graphButton = page.getByRole("button", { name: "Run graph analysis", exact: true });
  if (await graphButton.count()) {
    await graphButton.click();
    await expect(page.locator(".graph-analytics-results")).toBeVisible({ timeout: UI_TIMEOUT });
  }

  const hypothesisForm = page.locator(".hypothesis-form");
  if (await hypothesisForm.count()) {
    // Index 0 is the empty placeholder; choose two actual graph records so
    // the form exercises the same distinct-record rule as the API contract.
    await page.locator("#hypothesis-source").selectOption({ index: 1 });
    await page.locator("#hypothesis-target").selectOption({ index: 1 });
    await expect(page.getByRole("button", { name: "Record hypothesis" })).toBeEnabled();
    await page.getByRole("button", { name: "Record hypothesis" }).click();
    await expect(page.getByText(/Hypothesis recorded\./)).toBeVisible({ timeout: UI_TIMEOUT });
  }

  const claims = page.locator('fieldset.case-submission-form > div:nth-of-type(2) input[type="checkbox"]');
  await expect(claims.first()).toBeVisible();
  const claimCount = await claims.count();
  expect(claimCount).toBeGreaterThan(0);
  const suspect = page.locator('fieldset.case-submission-form > div:nth-of-type(1) input[type="checkbox"]').first();
  await expect(suspect).toBeVisible();
  await suspect.check();
  for (let claimIndex = 0; claimIndex < claimCount; claimIndex += 1) {
    await claims.nth(claimIndex).check();
  }
  await page.getByRole("button", { name: "Submit investigation" }).click();
  await expect(page.locator("#resolution-title")).toBeVisible({ timeout: UI_TIMEOUT });
  await expect(page.locator("#resolution-title")).not.toHaveText("");
  await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible({ timeout: UI_TIMEOUT });

  const back = page.getByRole("button", { name: /Back to (Academy catalogue|case catalogue)/i });
  await expect(back).toBeVisible();
  await back.click();
  await expect(page).toHaveURL(/\/paths\/[^/]+\/cases$/);
}

for (const path of paths) {
  test(`${path.caseId} completes its browser game loop`, async ({ page }) => {
    test.setTimeout(180_000);
    await completePath(page, path);
  });
}
