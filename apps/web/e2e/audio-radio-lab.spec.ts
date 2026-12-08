import { expect, test } from "./fixtures/guarded-page";

test("radio lab exposes pressure, graph explanations and tagging checks", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
  page.on("response", (response) => { if (response.status() >= 400) errors.push(`${response.status()} ${response.url()}`); });
  await page.goto("/interactive/fga-radio-lab.html");

  await expect(page.locator("h1", { hasText: "Pressure-aware radio" })).toBeVisible();
  await expect(page.locator("#graph .node")).not.toHaveCount(0);
  await page.getByRole("button", { name: "Track ended" }).click();
  await expect(page.locator("#radio-current")).not.toHaveText("—");
  const currentBeforeStationChange = await page.locator("#radio-current").textContent();
  await page.getByRole("button", { name: "Change station" }).click();
  await expect(page.locator("#radio-current")).toHaveText(currentBeforeStationChange ?? "");
  await expect(page.locator("#radio-queued")).not.toHaveText("—");
  await expect(page.locator("#radio-metrics")).toContainText("candidates");
  await page.getByRole("button", { name: "Run radio checks" }).click();
  await expect(page.locator("#radio-tests .check")).toHaveCount(4);

  await page.locator("[data-tab='tags']").click();
  await expect(page.locator("#tab-tags")).toBeVisible();
  await expect(page.locator("#song-select option").first()).toContainText("00");
  await expect(page.locator("#tag-main audio")).toHaveAttribute("src", /\/assets\/audio\/\d{2}-.*\.mp3$/);
  await page.getByRole("button", { name: "Run tag checks" }).click();
  await expect(page.locator("#tag-tests .check")).toHaveCount(3);
  expect(errors).toEqual([]);
});
