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

  await comic.click();
  await expect(status).toContainText("Vignette 2 of");

  await page.keyboard.press("Escape");
  await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
});

test("the opening narrative keeps fallback and quiet controls usable", async ({ page, guard }) => {
  guard.allowRequestFailure(/\/assets\//);
  guard.allowConsole(/net::ERR_FAILED|Failed to load resource/);
  guard.allowBrokenImage(/\/assets\//);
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
