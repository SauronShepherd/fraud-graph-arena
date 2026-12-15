import { expect, test } from "./fixtures/guarded-page";

import { enterPathsFromRoot, openCase, PATHS, submitFirstEvidence } from "./current-game";

const GENERATED_COMIC_CASES = [
  { pathIndex: 2, caseIndex: 2, openAsset: "/assets/comics/A2_OPEN_1_generated_sepia.png", closeAsset: "/assets/comics/A2_CLOSE_1_generated_sepia.png" },
  { pathIndex: 2, caseIndex: 3, openAsset: "/assets/comics/A3_OPEN_1_generated_sepia.png", closeAsset: "/assets/comics/A3_CLOSE_1_generated_sepia.png" },
  { pathIndex: 2, caseIndex: 4, openAsset: "/assets/comics/A4_OPEN_1_generated_sepia.png", closeAsset: "/assets/comics/A4_CLOSE_1_generated_sepia.png" },
  { pathIndex: 1, caseIndex: 3, openAsset: "/assets/comics/P3_OPEN_1_generated_sepia.png", closeAsset: "/assets/comics/P3_CLOSE_1_generated_sepia.png" },
  { pathIndex: 3, caseIndex: 2, openAsset: "/assets/comics/S1_OPEN_1_generated_sepia.png", closeAsset: "/assets/comics/S1_CLOSE_1_generated_sepia.png" },
  { pathIndex: 3, caseIndex: 1, openAsset: "/assets/comics/S2_OPEN_1_generated_sepia.png", closeAsset: "/assets/comics/S2_CLOSE_1_generated_sepia.png" },
  { pathIndex: 3, caseIndex: 3, openAsset: "/assets/comics/S3_OPEN_1_generated_sepia.png", closeAsset: "/assets/comics/S3_CLOSE_1_generated_sepia.png" },
] as const;

async function assertThreeFrameGeneratedComic(page: import("@playwright/test").Page, asset: string) {
  const comic = page.locator(".panel-by-panel--immersive");
  const status = comic.locator("p[role=\"status\"]");
  const stage = comic.locator(".panel-by-panel__stage");
  await expect(comic).toBeVisible();
  await expect(status).toHaveText(/Vignette 1 of 3/);
  await expect(stage).toHaveAttribute("data-comic-sheet", "true");
  await expect(stage).not.toHaveAttribute("data-comic-embedded-dialogue", "true");
  await expect(stage).toHaveAttribute("data-comic-dialogue-mode", "short-overlay");
  await expect(comic.locator(".panel-by-panel__crop img")).toHaveAttribute("src", asset);
  await expect(comic.locator(".panel-by-panel__bubble")).toHaveCount(2);
  const dialogue = await comic.locator(".panel-by-panel__bubble > span:not(.panel-by-panel__bubble-speaker)").allTextContents();
  expect(dialogue.every((line) => line.length <= 34)).toBe(true);
  for (let frame = 1; frame < 3; frame += 1) {
    await comic.click();
    await expect(status).toHaveText(new RegExp(`Vignette ${frame + 1} of 3`));
  }
  return comic;
}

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

test("generated reference sheets expose three concise story vignettes", async ({ page }) => {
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
  await expect(comic.locator(".panel-by-panel__crop img")).toHaveAttribute("src", "/assets/comics/A2_OPEN_1_generated_sepia.png");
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

test("every generated opening comic uses three distinct short-overlay vignettes", async ({ page }) => {
  test.setTimeout(120_000);
  for (const story of GENERATED_COMIC_CASES) {
    const path = PATHS[story.pathIndex];
    await page.goto("/paths");
    await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
    await page.locator(`button.selection-hotspot--${path.slug}`).click();
    await page.locator(`button.selection-hotspot--case-${story.caseIndex}`).click();
    await assertThreeFrameGeneratedComic(page, story.openAsset);
    await page.keyboard.press("Escape");
    await expect(page.locator("main.board-shell")).toBeVisible({ timeout: 30_000 });
  }
});

test("every generated closing comic keeps the same concise three-vignette contract", async ({ page }) => {
  test.setTimeout(120_000);
  for (const story of GENERATED_COMIC_CASES) {
    await openCase(page, story.pathIndex, story.caseIndex);
    await submitFirstEvidence(page);
    await assertThreeFrameGeneratedComic(page, story.closeAsset);
    await page.keyboard.press("Escape");
    await expect(page.locator("#resolution-title")).toBeVisible({ timeout: 30_000 });
  }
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
