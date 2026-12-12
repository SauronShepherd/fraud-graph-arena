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
  // The authoritative comic sheets contain their lettering inside each
  // restored vignette. Assert the crop contract and the embedded-dialogue
  // marker instead of looking for a duplicated HTML bubble layer.
  const stage = comic.locator(".panel-by-panel__stage");
  await expect(stage).toHaveAttribute("data-comic-sheet", "true");
  await expect(stage).toHaveAttribute("data-comic-embedded-dialogue", "true");
  await expect(comic.locator(".panel-by-panel__crop")).toHaveAttribute("data-comic-crop", "true");
  const frame = comic.locator(".panel-by-panel__crop img");
  await expect(frame).toBeVisible();
  await expect.poll(async () => frame.evaluate((image) => (image as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
  await expect(comic.locator(".panel-by-panel__bubbles")).toHaveCount(0);

  await comic.click();
  await expect(status).toContainText("Vignette 2 of");

  await page.keyboard.press("Escape");
  await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
});

test("textless missing-case sheets expose three concise story vignettes", async ({ page }) => {
  await enterPathsFromRoot(page);
  await page.locator("button.selection-hotspot--adult-dog").click();
  await page.locator("button.selection-hotspot--case-2").click();

  const comic = page.locator(".panel-by-panel--immersive");
  const status = comic.locator("p[role=\"status\"]");
  await expect(comic).toBeVisible();
  await expect(status).toHaveText(/Vignette 1 of 3/);
  await expect(comic.locator(".panel-by-panel__stage")).toHaveAttribute("data-comic-sheet", "true");
  await expect(comic.locator(".panel-by-panel__stage")).not.toHaveAttribute("data-comic-embedded-dialogue", "true");
  await expect(comic.locator(".panel-by-panel__stage")).toHaveAttribute("data-comic-dialogue-mode", "short-overlay");
  await expect(comic.locator(".panel-by-panel__bubbles")).toBeVisible();
  await expect(comic.getByText("Busy is not guilty.")).toBeVisible();
  await expect(comic.locator(".panel-by-panel__crop img")).toHaveAttribute("src", "/assets/comics/A2_OPEN_1_legacy_textless.png");
  await expect(comic.locator(".panel-by-panel__bubble")).toHaveCount(2);
  await expect.poll(async () => comic.locator(".panel-by-panel__bubble").allTextContents()).toEqual(["DETECTIVEBusy is not guilty.", "PARTNERTrace the rewards."]);

  for (let frame = 1; frame < 3; frame += 1) await comic.click();
  await expect(status).toHaveText(/Vignette 3 of 3/);
  await page.keyboard.press("Escape");
  await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
});

test("short overlay bubbles stay anchored to the vignette on mobile", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await enterPathsFromRoot(page);
  await page.locator("button.selection-hotspot--adult-dog").click();
  await page.locator("button.selection-hotspot--case-2").click();

  const comic = page.locator(".panel-by-panel--immersive");
  await expect(comic).toBeVisible();
  const stage = comic.locator(".panel-by-panel__stage");
  await expect(stage).toHaveCSS("background-image", /radial-gradient/);
  const crop = comic.locator(".panel-by-panel__crop");
  const bubbles = comic.locator(".panel-by-panel__bubbles");
  await expect(crop).toBeVisible();
  await expect(bubbles).toBeVisible();
  const cropBox = await crop.boundingBox();
  const bubbleLayerBox = await bubbles.boundingBox();
  expect(cropBox).not.toBeNull();
  expect(bubbleLayerBox).not.toBeNull();
  expect(Math.abs((bubbleLayerBox?.x ?? 0) - (cropBox?.x ?? 0))).toBeLessThanOrEqual(1);
  expect(Math.abs((bubbleLayerBox?.y ?? 0) - (cropBox?.y ?? 0))).toBeLessThanOrEqual(1);
  for (const bubble of await comic.locator(".panel-by-panel__bubble").all()) {
    const bubbleBox = await bubble.boundingBox();
    expect(bubbleBox).not.toBeNull();
    expect((bubbleBox?.x ?? 0) + (bubbleBox?.width ?? 0)).toBeLessThanOrEqual((cropBox?.x ?? 0) + (cropBox?.width ?? 0) + 1);
    expect((bubbleBox?.y ?? 0) + (bubbleBox?.height ?? 0)).toBeLessThanOrEqual((cropBox?.y ?? 0) + (cropBox?.height ?? 0) + 1);
  }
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
