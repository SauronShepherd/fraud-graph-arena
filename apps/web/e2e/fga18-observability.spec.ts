import { expect, test } from "@playwright/test";

import { openCase, openToolSection } from "./current-game";

test("a graph action carries the browser trace into the API request", async ({ page }) => {
  let graphTraceId: string | undefined;
  page.on("request", (request) => {
    if (request.url().includes("/investigations/graph-analytics")) {
      graphTraceId = request.headers()["x-trace-id"];
    }
  });

  await openCase(page, 0, 2);
  await openToolSection(page, "GraphFrames desk");
  await page.getByRole("button", { name: "Run graph analysis" }).click();
  await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });

  expect(graphTraceId).toMatch(/^[A-Za-z0-9._:-]{1,128}$/);
  expect(graphTraceId).not.toContain("player");
});
