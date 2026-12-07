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

  const radio = page.getByRole("region", { name: "Desk radio" });
  await expect(radio).toBeVisible();
  await radio.getByRole("button", { name: "Turn radio on" }).click();
  await expect(radio.getByRole("button", { name: "Turn radio off" })).toBeVisible();
  await radio.getByRole("button", { name: "Change radio station" }).click();
});
