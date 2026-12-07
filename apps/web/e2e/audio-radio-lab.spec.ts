import { expect, test } from "@playwright/test";

test("radio lab exposes pressure, graph explanations and tagging checks", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
  await page.goto("/interactive/fga-radio-lab.html");

  await expect(page.getByRole("heading", { name: /pressure, tags and a musical graph/i })).toBeVisible();
  await expect(page.locator("#graph .node")).not.toHaveCount(0);
  await page.getByRole("button", { name: "Track ended" }).click();
  await expect(page.locator("#radio-current")).not.toHaveText("—");
  await page.getByRole("button", { name: "Change station" }).click();
  await expect(page.locator("#radio-metrics")).toContainText("station changes");
  await page.getByRole("button", { name: "Run radio checks" }).click();
  await expect(page.locator("#radio-tests .check")).toHaveCount(4);

  await page.locator("[data-tab='tags']").click();
  await expect(page.locator("#tab-tags")).toBeVisible();
  await expect(page.locator("#song-select option").first()).toContainText("00");
  await expect(page.locator("#tag-main audio")).toHaveAttribute("src", /\/assets\/legacy\/audio\/\d{2}-.*\.mp3$/);
  await page.getByRole("button", { name: "Run tag checks" }).click();
  await expect(page.locator("#tag-tests .check")).toHaveCount(3);
  expect(errors).toEqual([]);
});
