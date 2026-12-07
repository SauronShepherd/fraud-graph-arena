import { readFile } from "node:fs/promises";
import path from "node:path";
import { expect, test, type Page } from "@playwright/test";

const paths = [
  { slug: "detective-academy", art: "SELECT_CASE_ACADEMY.png" },
  { slug: "puppy", art: "SELECT_CASE_PUPPY.png" },
  { slug: "adult-dog", art: "SELECT_CASE_ADULT.png" },
  { slug: "senior-dog", art: "SELECT_CASE_SENIOR.png" },
] as const;

async function assertImagesAreRendered(page: Page) {
  await expect.poll(
    () => page.locator("img").evaluateAll((images: HTMLImageElement[]) => images.every((image) => image.complete && image.naturalWidth > 0)),
    { timeout: 15_000 },
  ).toBe(true);
}

test.describe("visual catalogue and media registry", () => {
  test("renders every reviewed path and case selection surface", async ({ page }) => {
    await page.goto("/paths");
    await expect(page.locator(".selection-stage__art")).toHaveAttribute("src", /SELECT_PATH\.png$/);
    await assertImagesAreRendered(page);

    for (const pathEntry of paths) {
      await page.locator(`button.selection-hotspot--${pathEntry.slug}`).click();
      await expect(page.locator(".selection-stage__art")).toHaveAttribute("src", new RegExp(pathEntry.art.replace(".", "\\.")));
      await assertImagesAreRendered(page);
      await page.locator("a.selection-back-button").click();
      await expect(page.getByRole("heading", { name: /choose your investigation path/i })).toBeVisible();
    }
  });

  test("serves every imported legacy visual and audio asset", async ({ page }) => {
    const registryPath = path.resolve(process.cwd(), "../../config/narrative/legacy-media.v2.json");
    const media = JSON.parse(await readFile(registryPath, "utf8")) as {
      visual_library: Array<{ path: string }>;
      audio_archive: Array<{ path: string }>;
      audio: Record<string, { source: string }>;
    };
    await page.goto("/paths");
    const imageUrls = media.visual_library.map((item) => `/assets/${item.path}`);
    const imageFailures = await Promise.all(imageUrls.map(async (url) => {
      const response = await page.request.get(new URL(url, page.url()).toString());
      return response.ok() ? null : `${url} (${response.status()})`;
    }));
    expect(imageFailures.filter(Boolean)).toEqual([]);

    const audioUrls = [
      ...media.audio_archive.map((item) => `/assets/${item.path}`),
      ...Object.values(media.audio).map((item) => `/assets/${item.source}`),
    ];
    const audioFailures = await Promise.all(audioUrls.map(async (url) => {
      const response = await page.request.get(new URL(url, page.url()).toString());
      return response.ok() ? null : `${url} (${response.status()})`;
    }));
    expect(audioFailures.filter(Boolean)).toEqual([]);
  });
});
