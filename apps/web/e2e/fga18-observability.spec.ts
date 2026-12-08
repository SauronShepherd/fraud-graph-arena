import { expect, test } from "./fixtures/guarded-page";

import { openCase } from "./current-game";

test("a graph action carries the browser trace into the API request", async ({ page }) => {
  let graphTraceId: string | undefined;
  page.on("request", (request) => {
    if (request.url().includes("/investigations/genie")) {
      graphTraceId = request.headers()["x-trace-id"];
    }
  });

  await openCase(page, 0, 2);
  await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
  await page.getByRole("textbox", { name: "Genie command" }).fill("List all relationships using GraphFrames");
  await page.getByRole("button", { name: "Run Genie command" }).click();
  await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });

  expect(graphTraceId).toMatch(/^[A-Za-z0-9._:-]{1,128}$/);
  expect(graphTraceId).not.toContain("player");
});
