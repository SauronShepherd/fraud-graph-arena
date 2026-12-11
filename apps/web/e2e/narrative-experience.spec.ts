import { expect, test } from "./fixtures/guarded-page";

import { enterPathsFromRoot, openCase } from "./current-game";

test("the opening comic advances one complete vignette per input", async ({ page }) => {
  await enterPathsFromRoot(page);
  await page.locator("button.selection-hotspot--detective-academy").click();
  await page.locator("button.selection-hotspot--case-1").click();

  const comic = page.locator(".panel-by-panel--immersive");
  const status = comic.locator("p[role=\"status\"]");
  await expect(comic).toBeVisible();
  await expect(status).toContainText("Vignette 1 of");
  await expect(comic.locator(".panel-by-panel__bubbles")).toBeVisible();
  await expect(comic.locator(".panel-by-panel__bubble").first()).toBeVisible();

  await comic.click();
  await expect(status).toContainText("Vignette 2 of");

  await page.keyboard.press("Escape");
  await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
});

test("the opening narrative keeps fallback and quiet controls usable", async ({ page }) => {
  await page.route("**/assets/**", async (route) => {
    if (/\.(?:png|jpe?g|webp|svg)(?:\?|$)/i.test(route.request().url())) return route.abort();
    return route.continue();
  });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await openCase(page, 0, 1);
  await expect(page.locator("main.board-shell")).toBeVisible();

  const radio = page.getByRole("region", { name: "Desk radio" });
  await expect(radio).toBeVisible();
  await radio.getByRole("button", { name: "Turn radio on" }).click();
  await expect(radio.getByRole("button", { name: "Turn radio off" })).toBeVisible();
  await radio.getByRole("button", { name: "Change radio station" }).click();
});

test("the immersive fallback exposes the current comic transcript", async ({ page }) => {
  await page.route("**/assets/**", async (route) => {
    if (/\/assets\/comics\//.test(route.request().url()) && /\.(?:png|jpe?g|webp|svg)(?:\?|$)/i.test(route.request().url())) return route.abort();
    return route.continue();
  });
  await enterPathsFromRoot(page);
  await page.locator("button.selection-hotspot--detective-academy").click();
  await page.locator("button.selection-hotspot--case-1").click();

  const comic = page.locator(".panel-by-panel--immersive");
  await expect(comic.locator(".comic-fallback__transcript")).toBeVisible();
  await expect(comic.locator(".comic-fallback__transcript")).toHaveText(/\b[A-Z][A-Z ]+:\s+\S+/);
  await page.keyboard.press("Escape");
  await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
});
