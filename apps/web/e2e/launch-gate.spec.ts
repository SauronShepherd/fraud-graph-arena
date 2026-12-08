import { expect, test } from "./fixtures/guarded-page";
import AxeBuilder from "@axe-core/playwright";

test("launch gate opens the fullscreen game shell with navigation music and full-bleed art", async ({ page }) => {
  await page.goto("/");

  await expect(page.locator(".launch-gate")).toBeVisible();
  await expect(page.locator(".launch-gate__icon")).toHaveAttribute("src", /hercule-perrot-graph\.png$/);
  const background = page.locator(".game-background");
  await expect(background).toHaveAttribute("src", "/assets/board/v1/candidates/detective-office-variant-01.png");
  await expect.poll(() => background.evaluate((image) => (image as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
  const backgroundResponse = await page.request.get("/assets/board/v1/candidates/detective-office-variant-01.png");
  expect(backgroundResponse.status()).toBe(200);
  await expect(page.locator("audio[data-navigation-music]")).toHaveAttribute("src", /00-the-alibi-that-blinked\.mp3$/);
  await expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  await page.getByRole("button", { name: /click hercule to enter/i }).click();
  await expect(page.locator(".launch-gate")).toHaveCount(0);
  await expect(page).toHaveURL(/\/paths$/);
  await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
});
