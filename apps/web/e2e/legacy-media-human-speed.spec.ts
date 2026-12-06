import { readFile } from "node:fs/promises";
import path from "node:path";
import { expect, test, type Locator, type Page } from "@playwright/test";

const HUMAN_STEP_MS = 220;

const paths = [
  { name: /detective academy/i, pathId: "DETECTIVE_ACADEMY", art: "SELECT_CASE_ACADEMY.png", cases: ["ACADEMY_T01", "ACADEMY_T02", "ACADEMY_T03"] },
  { name: /puppy/i, pathId: "PUPPY", art: "SELECT_CASE_PUPPY.png", cases: ["BISCUIT_RELIEF", "CEO_BARKED_TWICE", "MADDOG"] },
  { name: /adult dog/i, pathId: "ADULT_DOG", art: "SELECT_CASE_ADULT.png", cases: ["BONE_LEDGER", "DOWNLINE", "GOLDEN_HYDRANT", "PHANTOM_VET"] },
  { name: /senior dog/i, pathId: "SENIOR_DOG", art: "SELECT_CASE_SENIOR.png", cases: ["CRYPTO_KENNEL_LONG_CON", "LOVE_LEASHES_OFFSHORE", "PANAMA_PAWPERS"] },
] as const;

const cases = paths.flatMap((path) => path.cases.map((caseId) => ({ ...path, caseId })));

async function humanPause(page: Page) {
  await page.waitForTimeout(HUMAN_STEP_MS);
}

async function clickLikeAHuman(page: Page, target: Locator) {
  await target.scrollIntoViewIfNeeded();
  await humanPause(page);
  await target.click();
  await humanPause(page);
}

async function captureVisual(page: Page, label: string) {
  const screenshot = await page.screenshot({ animations: "disabled", fullPage: true });
  expect(screenshot.byteLength, `${label} should produce a non-empty visual receipt`).toBeGreaterThan(10_000);
  await test.info().attach(`legacy-${label}.png`, { body: screenshot, contentType: "image/png" });
}

async function assertImagesAreRendered(page: Page, label: string) {
  await expect.poll(
    () => page.locator("img").evaluateAll((images) => images.every((image) => image.complete && image.naturalWidth > 0)),
    { timeout: 15_000, message: `${label} images should finish decoding` },
  ).toBe(true);
  const brokenImages = await page.locator("img").evaluateAll((images) => images
    .map((image) => ({ src: image.currentSrc || image.getAttribute("src") || "", complete: image.complete, width: image.naturalWidth }))
    .filter((image) => image.src && (!image.complete || image.width === 0)));
  expect(brokenImages, `${label} has broken images`).toEqual([]);
  await expect(page.locator(".comic-fallback"), `${label} should not need a visual fallback`).toHaveCount(0);
}

async function assertAudioIsReachable(page: Page, label: string) {
  const sources = await page.locator("audio[data-audio-asset], .optional-audio-cue audio").evaluateAll((elements) => elements
    .map((element) => element.currentSrc || element.getAttribute("src") || "")
    .filter(Boolean));
  expect(sources, `${label} should expose its optional audio source`).not.toHaveLength(0);
  for (const source of sources) {
    const response = await page.request.get(new URL(source, page.url()).toString());
    expect(response.ok(), `${label} audio ${source} should be downloadable`).toBeTruthy();
  }
}

async function openCase(page: Page, caseId: string, pathName: RegExp) {
  await page.goto("/paths");
  await humanPause(page);
  await clickLikeAHuman(page, page.getByRole("button", { name: pathName }));
  const card = page.locator(".case-card").filter({ hasText: caseId });
  await expect(card).toBeVisible();
  await clickLikeAHuman(page, card.getByRole("button", { name: /open (training case|case file)/i }));
}

async function completeCaseAtHumanSpeed(page: Page, caseId: string, pathName: RegExp) {
  const pageErrors: string[] = [];
  page.on("pageerror", (error) => pageErrors.push(error.message));

  await openCase(page, caseId, pathName);
  await expect(page.locator("main.comic-shell")).toBeVisible();
  await assertImagesAreRendered(page, `${caseId} opening`);
  await assertAudioIsReachable(page, `${caseId} opening`);
  await captureVisual(page, `${caseId}-opening-01`);

  const progress = await page.locator("main.comic-shell > p.comic-progress").textContent();
  const openingPages = Number(progress?.match(/of\s+(\d+)/i)?.[1] ?? 1);
  for (let index = 1; index < openingPages; index += 1) {
    await clickLikeAHuman(page, page.getByRole("button", { name: /next page/i }));
    await assertImagesAreRendered(page, `${caseId} opening page ${index + 1}`);
    await captureVisual(page, `${caseId}-opening-${String(index + 1).padStart(2, "0")}`);
  }

  const transcript = page.getByText("Open transcript").first();
  await clickLikeAHuman(page, transcript);
  await expect(page.locator(".comic-transcript").first()).toBeVisible();
  const audioButton = page.getByRole("button", { name: /play optional soundtrack/i });
  if (await audioButton.count()) await clickLikeAHuman(page, audioButton);

  await clickLikeAHuman(page, page.getByRole("button", { name: /enter the (academy|case board)/i }));
  // The Senior path deliberately carries the largest published graph. Allow the
  // authoritative workspace projection to finish instead of treating its loading
  // state as a visual navigation failure.
  await expect(page.getByRole("heading", { name: /evidence graph/i })).toBeVisible({ timeout: 30_000 });
  await assertImagesAreRendered(page, `${caseId} board`);
  await captureVisual(page, `${caseId}-board`);

  const identityButton = page.getByRole("button", { name: "Run identity analysis" });
  if (await identityButton.count()) {
    await clickLikeAHuman(page, identityButton);
    await expect(page.getByText(/Analysis:/).first()).toBeVisible({ timeout: 30_000 });
  }
  const graphButton = page.getByRole("button", { name: "Run graph analysis", exact: true });
  if (await graphButton.count()) {
    await clickLikeAHuman(page, graphButton);
    await expect(page.locator(".graph-analytics-results")).toBeVisible({ timeout: 30_000 });
  }

  const hypothesisForm = page.locator(".hypothesis-form");
  if (await hypothesisForm.count()) {
    await page.locator("#hypothesis-source").selectOption({ index: 1 });
    await page.locator("#hypothesis-target").selectOption({ index: 1 });
    await humanPause(page);
    const record = page.getByRole("button", { name: "Record hypothesis" });
    await expect(record).toBeEnabled();
    await clickLikeAHuman(page, record);
    await expect(page.getByText(/Hypothesis recorded\./)).toBeVisible();
  }

  const claims = page.locator('fieldset.case-submission-form > div:nth-of-type(2) input[type="checkbox"]');
  await expect(claims.first()).toBeVisible();
  const claimCount = await claims.count();
  expect(claimCount).toBeGreaterThan(0);
  await page.locator('fieldset.case-submission-form > div:nth-of-type(1) input[type="checkbox"]').first().check();
  for (let index = 0; index < claimCount; index += 1) {
    await claims.nth(index).check();
    await humanPause(page);
  }
  const submitButton = page.getByRole("button", { name: "Submit investigation" });
  // The largest Senior package can still be completing an authoritative
  // screen transition after its last board refresh.  Do not click a disabled
  // button and then report a missing resolution as if submission had failed.
  await expect(submitButton).toBeEnabled({ timeout: 30_000 });
  await clickLikeAHuman(page, submitButton);
  await expect(page.locator("#resolution-title")).toBeVisible({ timeout: 30_000 });
  await expect(page.locator(".resolution-dialogue")).toBeVisible();
  await assertImagesAreRendered(page, `${caseId} closing`);
  await assertAudioIsReachable(page, `${caseId} closing`);
  await captureVisual(page, `${caseId}-closing`);

  const closingTranscript = page.locator(".resolution-dialogue details").first();
  if (await closingTranscript.count()) {
    await clickLikeAHuman(page, closingTranscript.getByText("Open transcript"));
    await expect(page.locator(".resolution-dialogue .comic-transcript").first()).toBeVisible();
  }
  const closingAudio = page.getByRole("button", { name: /play optional soundtrack/i });
  if (await closingAudio.count()) await clickLikeAHuman(page, closingAudio);
  await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();
  await expect(pageErrors, `${caseId} should not raise browser errors`).toEqual([]);

  await clickLikeAHuman(page, page.getByRole("button", { name: /Back to (Academy catalogue|case catalogue)/i }));
  await expect(page).toHaveURL(/\/paths\/[^/]+\/cases$/);
  await captureVisual(page, `${caseId}-catalogue-return`);
}

test.describe("legacy visual catalogue", () => {
  test("renders every reviewed path and case selection surface", async ({ page }) => {
    await page.goto("/paths");
    await expect(page.locator(".selection-art-frame img")).toHaveAttribute("src", /SELECT_PATH\.png$/);
    await assertImagesAreRendered(page, "path selection");
    await captureVisual(page, "path-selection");

    for (const path of paths) {
      await clickLikeAHuman(page, page.getByRole("button", { name: path.name }));
      await expect(page.locator(".selection-art-frame img")).toHaveAttribute("src", new RegExp(path.art.replace(".", "\\.")));
      await assertImagesAreRendered(page, `${path.pathId} case selection`);
      await captureVisual(page, `${path.pathId.toLowerCase()}-case-selection`);
      await page.goto("/paths");
      await humanPause(page);
    }
  });

  test("decodes the complete imported legacy visual library and serves its audio archive", async ({ page }) => {
    test.setTimeout(180_000);
    const registryPath = path.resolve(process.cwd(), "../../config/narrative/legacy-media.v2.json");
    const media = JSON.parse(await readFile(registryPath, "utf8")) as {
      visual_library: Array<{ path: string }>;
      audio_archive: Array<{ path: string }>;
      audio: Record<string, { source: string }>;
    };
    await page.goto("/paths");
    await expect(page.locator(".selection-art-frame img")).toHaveAttribute("src", /SELECT_PATH\.png$/);

    const imageUrls = media.visual_library.map((item) => `/assets/${item.path}`);
    const imageResult = await page.evaluate(async (urls) => {
      const grid = document.createElement("section");
      grid.setAttribute("data-testid", "legacy-visual-audit-grid");
      grid.setAttribute("aria-label", "Complete legacy visual asset audit");
      Object.assign(grid.style, {
        display: "grid",
        gridTemplateColumns: "repeat(8, minmax(0, 1fr))",
        gap: "8px",
        marginTop: "24px",
        padding: "16px",
        background: "#15120f",
      });
      document.body.appendChild(grid);
      const images = urls.map((url) => {
        const image = document.createElement("img");
        image.src = url;
        image.alt = `Legacy visual audit ${url}`;
        image.width = 160;
        image.height = 92;
        image.style.width = "100%";
        image.style.height = "92px";
        image.style.objectFit = "cover";
        image.style.background = "#2b241d";
        grid.appendChild(image);
        return image;
      });
      const failures: string[] = [];
      await Promise.all(images.map((image) => new Promise<void>((resolve) => {
        const finish = () => {
          if (!image.complete || image.naturalWidth === 0) failures.push(image.src);
          resolve();
        };
        if (image.complete) finish();
        else {
          image.addEventListener("load", finish, { once: true });
          image.addEventListener("error", finish, { once: true });
        }
      })));
      return { count: images.length, failures };
    }, imageUrls);
    expect(imageResult.count).toBe(174);
    expect(imageResult.failures, "every imported legacy image must decode in a real browser").toEqual([]);
    await captureVisual(page, "complete-legacy-visual-library");

    const audioUrls = [
      ...media.audio_archive.map((item) => `/assets/${item.path}`),
      ...Object.values(media.audio).map((item) => `/assets/${item.source}`),
    ];
    const audioFailures = await Promise.all(audioUrls.map(async (url) => {
      const response = await page.request.get(new URL(url, page.url()).toString());
      return response.ok() ? null : `${url} (${response.status()})`;
    }));
    expect(audioUrls).toHaveLength(65);
    expect(audioFailures.filter(Boolean), "every imported legacy audio file must be served").toEqual([]);
  });
});

for (const path of cases) {
  test(`${path.caseId} completes the complete visual game loop at human speed`, async ({ page }) => {
    test.setTimeout(240_000);
    await completeCaseAtHumanSpeed(page, path.caseId, path.name);
  });
}
