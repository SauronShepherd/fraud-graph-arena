import { expect, type Page } from "@playwright/test";

export const PATHS = [
  { slug: "detective-academy", id: "DETECTIVE_ACADEMY", label: /detective academy/i, cases: ["ACADEMY_T01", "ACADEMY_T02", "ACADEMY_T03"] },
  { slug: "puppy", id: "PUPPY", label: /puppy/i, cases: ["MADDOG", "CEO_BARKED_TWICE", "BISCUIT_RELIEF"] },
  { slug: "adult-dog", id: "ADULT_DOG", label: /adult dog/i, cases: ["BONE_LEDGER", "DOWNLINE", "PHANTOM_VET", "GOLDEN_HYDRANT"] },
  { slug: "senior-dog", id: "SENIOR_DOG", label: /senior dog/i, cases: ["LOVE_LEASHES_OFFSHORE", "CRYPTO_KENNEL_LONG_CON", "PANAMA_PAWPERS"] },
] as const;

export async function enterPathsFromRoot(page: Page) {
  await page.goto("/");
  const launch = page.locator("button.launch-gate__button");
  if (await launch.count()) await launch.click();
  await page.getByRole("link", { name: /choose your trench coat/i }).click();
  await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
}

export async function openCase(page: Page, pathIndex: number, caseIndex: number) {
  const path = PATHS[pathIndex];
  await page.goto("/paths");
  await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
  await page.locator(`button.selection-hotspot--${path.slug}`).click();
  await page.locator(`button.selection-hotspot--case-${caseIndex}`).click();
  await page.getByText("Press Escape to skip the comic.").waitFor({ state: "visible", timeout: 15_000 });
  await page.keyboard.press("Escape");
  await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
  await expect(page.locator("body")).toContainText(path.cases[caseIndex - 1]);
  return path;
}

export async function openInvestigationTools(page: Page) {
  const drawer = page.locator("details.board-investigator-drawer");
  const isOpen = await drawer.evaluate((element) => (element as HTMLDetailsElement).open);
  if (!isOpen) await drawer.locator(":scope > summary").click({ force: true });
  return drawer;
}

export async function openToolSection(page: Page, text: string) {
  await openInvestigationTools(page);
  const section = page.locator("details.board-tool-section").filter({ hasText: text });
  const isOpen = await section.evaluate((element) => (element as HTMLDetailsElement).open);
  if (!isOpen) await section.locator(":scope > summary").click({ force: true });
  return section;
}

export async function submitFirstEvidence(page: Page) {
  await openInvestigationTools(page);
  const submission = page.locator("details.board-submission-section");
  const isOpen = await submission.evaluate((element) => (element as HTMLDetailsElement).open);
  if (!isOpen) await submission.locator(":scope > summary").click({ force: true });
  await submission.locator('input[type="checkbox"]').first().check();
  await submission.getByRole("button", { name: "Submit investigation" }).click();
  await expect(page.locator("#resolution-title")).toBeVisible({ timeout: 30_000 });
}

export async function openResolutionLedger(page: Page) {
  const ledger = page.locator("details.resolution-utility").filter({ hasText: "Investigation ledger" });
  const isOpen = await ledger.evaluate((element) => (element as HTMLDetailsElement).open);
  if (!isOpen) await ledger.locator(":scope > summary").click({ force: true });
  return ledger;
}

export async function assertNoScroll(page: Page) {
  const dimensions = await page.evaluate(() => ({
    width: document.documentElement.scrollWidth,
    height: document.documentElement.scrollHeight,
    viewportWidth: window.innerWidth,
    viewportHeight: window.innerHeight,
  }));
  expect(dimensions.width).toBe(dimensions.viewportWidth);
  expect(dimensions.height).toBe(dimensions.viewportHeight);
}
