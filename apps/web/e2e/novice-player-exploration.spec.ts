import { expect, test, type Page } from "@playwright/test";

const HUMAN_STEP_MS = 220;

async function pauseLikeANovice(page: Page) {
  await page.waitForTimeout(HUMAN_STEP_MS);
}

async function capture(page: Page, label: string) {
  const screenshot = await page.screenshot({ animations: "disabled", fullPage: true });
  expect(screenshot.byteLength, `${label} should have a visual receipt`).toBeGreaterThan(10_000);
  await test.info().attach(`novice-${label}.png`, { body: screenshot, contentType: "image/png" });
}

test("a high-intelligence novice recovers from wrong turns and still closes a case", async ({ page }) => {
  test.setTimeout(180_000);
  const pageErrors: string[] = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));

  // Start with a nonsense URL, then recover as a player who has not read the manual.
  await page.goto("/this-route-does-not-exist");
  await expect(page.getByRole("button", { name: /click hercule to enter/i })).toBeVisible();
  await capture(page, "invalid-route-recovery");
  await page.getByRole("button", { name: /click hercule to enter/i }).click();
  await page.getByRole("link", { name: /choose your trench coat/i }).click();
  await page.getByRole("button", { name: /puppy/i }).click();

  const caseCard = page.locator(".case-card").filter({ hasText: "MADDOG" });
  await expect(caseCard).toBeVisible();
  await capture(page, "puppy-catalogue");
  await caseCard.getByRole("button", { name: /open case file/i }).click();

  // Explore the comic like a novice: test the disabled back action, open the
  // transcript, advance, reload, go back, then advance again.
  const progress = page.locator("main.comic-shell > p.comic-progress");
  await expect(progress).toBeVisible();
  await expect(page.getByRole("button", { name: "Previous page" })).toBeDisabled();
  await page.getByText("Open transcript").first().click();
  await expect(page.locator(".comic-transcript").first()).toBeVisible();
  const next = page.getByRole("button", { name: "Next page" });
  if (await next.count()) {
    await next.click();
    await expect(progress).toHaveText(/Page 2 of \d+/i);
    await page.reload();
    await expect(progress).toHaveText(/Page 2 of \d+/i);
    await page.getByRole("button", { name: "Previous page" }).click();
    await expect(progress).toHaveText(/Page 1 of \d+/i);
    let pagesAdvanced = 0;
    while (await page.getByRole("button", { name: "Next page" }).count()) {
      await page.getByRole("button", { name: "Next page" }).click();
      pagesAdvanced += 1;
      if (pagesAdvanced > 20) throw new Error("novice exploration exceeded the opening page guard");
    }
    await expect(page.getByRole("button", { name: /enter the case board/i })).toBeVisible();
  }
  const audioButton = page.getByRole("button", { name: /play optional soundtrack/i });
  if (await audioButton.count()) await audioButton.click();
  await pauseLikeANovice(page);
  await capture(page, "opening-after-recovery");

  await page.getByRole("button", { name: /enter the case board/i }).click();
  await expect(page.getByRole("heading", { name: /evidence graph/i })).toBeVisible({ timeout: 30_000 });
  await page.reload();
  await expect(page.getByRole("heading", { name: /evidence graph/i })).toBeVisible({ timeout: 30_000 });

  // Click harmless unavailable tools and inspect a graph record twice. These
  // are deliberate off-golden-path inputs, not shortcuts around the API.
  const unavailableTool = page.locator("button.typewriter-key[data-state='NOT_IMPLEMENTED']").first();
  if (await unavailableTool.count()) await unavailableTool.click();
  const graphNode = page.locator(".graph-node-actions button").first();
  if (await graphNode.count()) {
    await graphNode.click();
    await graphNode.click();
  }

  const hypothesis = page.locator(".hypothesis-form");
  if (await hypothesis.count()) {
    const from = page.locator("#hypothesis-source");
    const to = page.locator("#hypothesis-target");
    await from.selectOption({ index: 1 });
    await to.selectOption({ index: 0 });
    await expect(page.getByRole("button", { name: "Record hypothesis" })).toBeDisabled();
    await to.selectOption({ index: 1 });
    await expect(page.getByRole("button", { name: "Record hypothesis" })).toBeEnabled();
    await page.getByRole("button", { name: "Record hypothesis" }).click();
    await expect(page.getByText(/Hypothesis recorded\./)).toBeVisible();
  }

  const graphAnalysis = page.getByRole("button", { name: "Run graph analysis", exact: true });
  if (await graphAnalysis.count()) {
    await graphAnalysis.click();
    await expect(page.locator(".graph-analytics-results")).toBeVisible();
    // Repeat the same question to exercise the bounded cache/idempotency path.
    await graphAnalysis.click();
    await expect(page.locator(".graph-analytics-results")).toBeVisible();
  }

  // Deliberately submit an empty accusation. The public receipt must remain
  // reachable and the browser must not crash or reveal protected truth.
  await page.getByRole("button", { name: "Submit investigation" }).click();
  await expect(page.locator("#resolution-title")).toBeVisible();
  await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();
  await capture(page, "empty-submission-receipt");
  expect(pageErrors, "wrong turns should not create browser exceptions").toEqual([]);

  await page.getByRole("button", { name: /Back to case catalogue/i }).click();
  await expect(page).toHaveURL(/\/paths\/PUPPY\/cases$/);
});
