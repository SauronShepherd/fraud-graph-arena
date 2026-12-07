import { expect, test } from "@playwright/test";

import { openCase } from "./current-game";

test("the opening narrative keeps fallback and quiet controls usable", async ({ page }) => {
  await page.route("**/assets/**", async (route) => {
    if (/\.(?:png|jpe?g|webp|svg)(?:\?|$)/i.test(route.request().url())) return route.abort();
    return route.continue();
  });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await openCase(page, 0, 1);
  await expect(page.locator("main.board-shell")).toBeVisible();

  const drawer = page.locator("details.board-investigator-drawer");
  await drawer.locator(":scope > summary").click();
  await expect(page.getByRole("button", { name: /mute all audio/i })).toBeVisible();
  await page.getByRole("button", { name: /mute all audio/i }).click();
  await expect(page.getByRole("button", { name: /unmute all audio|audio muted/i })).toBeVisible();
  await expect(page.locator(".adaptive-radio")).toBeVisible();
});
