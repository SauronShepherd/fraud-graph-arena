import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import type { Page } from "@playwright/test";

import { PATHS, openResolutionLedger } from "./current-game";
import { expect, test } from "./fixtures/guarded-page";

const viewports = [
  { width: 1440, height: 900 },
  { width: 375, height: 812, reducedMotion: true },
  { width: 1920, height: 1080 },
  { width: 1366, height: 768 },
  { width: 1280, height: 720 },
  { width: 768, height: 1024 },
  { width: 2560, height: 1080 },
];

type Viewport = typeof viewports[number];
type Path = typeof PATHS[number];
type Capture = (state: string) => Promise<void>;

async function readLayout(page: Page) {
  return page.evaluate(() => {
    const root = document.documentElement;
    const displayable = (element: Element) => {
      const style = getComputedStyle(element);
      return style.visibility === "visible" && style.display !== "none" && !element.closest(".sr-only,[inert],[hidden]");
    };
    const describe = (element: Element) => ({
      tag: element.tagName.toLowerCase(),
      id: element.id || undefined,
      className: element.getAttribute("class") || undefined,
      text: (element.getAttribute("aria-label") ?? element.textContent ?? "").trim().replace(/\s+/g, " ").slice(0, 120),
    });
    const box = (element: HTMLElement) => {
      const { x, y, width, height } = element.getBoundingClientRect();
      const round = (value: number) => Math.round(value * 10) / 10;
      return { x: round(x), y: round(y), width: round(width), height: round(height) };
    };
    const paint = (element: HTMLElement) => {
      const style = getComputedStyle(element);
      return {
        color: style.color,
        backgroundColor: style.backgroundColor,
        backgroundImage: style.backgroundImage,
        border: style.border,
        boxShadow: style.boxShadow,
      };
    };
    const headings = [...document.querySelectorAll<HTMLElement>("h1,h2,h3")]
      .filter((element) => displayable(element) && element.offsetWidth > 1 && element.offsetHeight > 1)
      .map((heading) => ({
        ...describe(heading),
        ...box(heading),
        fontSize: getComputedStyle(heading).fontSize,
        clipped: heading.scrollWidth > heading.clientWidth + 1 || heading.scrollHeight > heading.clientHeight + 1,
        paint: paint(heading),
        container: heading.parentElement && { ...describe(heading.parentElement), ...box(heading.parentElement), ...paint(heading.parentElement) },
      }));
    const controls = [...document.querySelectorAll<HTMLElement>("button,a[href],input:not([type=hidden]),select,textarea,summary")]
      .filter((element) => displayable(element) && !element.closest("details:not([open]) > :not(summary)"));
    const images = [...document.images].filter(displayable).map((image) => ({
      ...describe(image),
      src: new URL(image.currentSrc || image.src).pathname,
      width: image.naturalWidth,
      height: image.naturalHeight,
      complete: image.complete,
    }));
    return {
      route: location.pathname,
      viewportWidth: root.clientWidth,
      viewportHeight: root.clientHeight,
      documentWidth: root.scrollWidth,
      documentHeight: root.scrollHeight,
      headings,
      controls: controls.length,
      zeroSizeControls: controls.filter((control) => !control.offsetWidth || !control.offsetHeight).map(describe),
      images,
    };
  });
}

function audit(viewport: Viewport, scenario: string, journey: (page: Page, capture: Capture) => Promise<void>) {
  const size = `${viewport.width}x${viewport.height}`;
  test(`${size} ${scenario}`, { tag: "@visual-audit" }, async ({ page, baseURL }, testInfo) => {
    test.setTimeout(100_000);
    const output = process.env.FGA_QA_ARTIFACTS;
    const localUrl = baseURL && new URL(baseURL);
    if (!output || !localUrl || localUrl.protocol !== "http:" || localUrl.hostname !== "127.0.0.1" || !localUrl.port) {
      throw new Error("Provide FGA_QA_ARTIFACTS and the isolated QA server URL in FGA_E2E_BASE_URL.");
    }

    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    if (viewport.reducedMotion) await page.emulateMedia({ reducedMotion: "reduce" });
    const folder = join(output, size);
    await mkdir(folder, { recursive: true });
    const frames: Array<{ state: string; png: string; layout: Awaited<ReturnType<typeof readLayout>> }> = [];
    async function capture(state: string) {
      const png = `${scenario}-${String(frames.length + 1).padStart(2, "0")}-${state}.png`;
      await page.screenshot({
        path: join(folder, png),
        animations: "disabled",
        caret: "hide",
        fullPage: true,
        timeout: 10_000,
      });
      const layout = await readLayout(page);
      frames.push({ state, png, layout });
      if (state === "failure") return;
      expect.soft(layout.documentWidth - layout.viewportWidth, `${state}: horizontal overflow`).toBeLessThanOrEqual(1);
      expect.soft(layout.zeroSizeControls, `${state}: zero-size interactive controls`).toEqual([]);
      expect.soft(layout.images.filter((image) => image.complete && image.width === 0), `${state}: broken images`).toEqual([]);
    }

    let journeyCompleted = false;
    try {
      await journey(page, capture);
      journeyCompleted = true;
    } finally {
      const errors = testInfo.errors.map((error) => error.message);
      let failureCaptureError: string | undefined;
      if (!journeyCompleted) {
        try {
          await capture("failure");
        } catch (error) {
          failureCaptureError = String(error);
        }
      }
      await writeFile(join(folder, `${scenario}.json`), JSON.stringify({
        viewport, scenario, journeyCompleted, errors, failureCaptureError, frames,
      }, null, 2));
    }
  });
}

async function openCatalogue(page: Page, path: Path) {
  await page.goto("/paths");
  await page.locator(`button.selection-hotspot--${path.slug}`).click();
  await expect(page.locator("#case-selection-title")).toBeVisible();
}

async function captureInvestigation(page: Page, capture: Capture, path: Path, caseIndex: number) {
  await openCatalogue(page, path);
  await page.locator(`button.selection-hotspot--case-${caseIndex}`).click();
  const comic = page.locator("main.comic-experience .panel-by-panel--immersive");
  const openingStatus = comic.locator('[role="status"]');
  await expect(openingStatus).toContainText("Vignette 1 of");
  await expect(comic.locator(".panel-by-panel__stage img")).toBeVisible();
  await capture("opening");

  await comic.click();
  await expect(openingStatus).toContainText("Vignette 2 of");
  await expect(comic.locator(".panel-by-panel__stage img")).toBeVisible();
  await capture("opening-next");
  await page.keyboard.press("Escape");

  const board = page.locator("main.board-shell");
  await expect(board.locator("#board-title")).toBeVisible({ timeout: 30_000 });
  await expect(board).toContainText(path.cases[caseIndex - 1]);
  await expect(board.locator(".graph-canvas")).toBeVisible();
  await capture("board");
  await board.locator(".graph-node").first().click();
  await expect(board.locator(".graph-context-panel")).toContainText("selected node");
  await capture("selected-node");

  await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
  await page.getByRole("textbox", { name: "Genie command" }).fill("List all relationships using GraphFrames");
  await page.getByRole("button", { name: "Run Genie command" }).click();
  await expect(board.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });
  await expect(board.locator(".graph-edge")).not.toHaveCount(0, { timeout: 30_000 });
  await capture("graphframes");

  await page.getByRole("button", { name: "File investigation" }).click();
  const drawer = page.getByRole("dialog", { name: "File the investigation" });
  await expect(drawer).toBeVisible();
  await capture("submission");
  await drawer.getByRole("button", { name: "Submit investigation" }).click();
  await expect(page.locator("#resolution-title")).toBeVisible({ timeout: 30_000 });
  await expect(page.locator("#closing-title")).toBeVisible();
  await expect(page.locator(".resolution-dialogue .panel-by-panel__stage img")).toBeVisible();
  await capture("receipt-closing");

  const ledger = await openResolutionLedger(page);
  await expect(ledger.locator("li").first()).toBeVisible();
  await ledger.scrollIntoViewIfNeeded();
  await capture("ledger");
}

const full = process.env.FGA_QA_VISUAL_PROFILE === "full";
for (const viewport of full ? viewports : viewports.slice(0, 2)) {
  audit(viewport, "navigation", async (page, capture) => {
    await page.goto("/");
    const launch = page.getByRole("button", { name: /click hercule to enter/i });
    await expect(launch).toBeVisible();
    await capture("launch");
    await page.keyboard.press("Tab");
    await expect(launch).toBeFocused();
    await capture("launch-keyboard-focus");
    await page.keyboard.press("Enter");
    await expect(page.locator("#path-selection-title")).toBeVisible();
    await capture("paths");
  });

  for (const path of PATHS) {
    audit(viewport, `catalogue-${path.slug}`, async (page, capture) => {
      await openCatalogue(page, path);
      await expect(page.locator("button.selection-hotspot--case-1")).toBeVisible();
      await capture("catalogue");
    });
  }

  audit(viewport, "investigation-academy", (page, capture) => captureInvestigation(page, capture, PATHS[0], 2));
  if (full && viewports.indexOf(viewport) < 2) {
    for (const path of PATHS.slice(1)) {
      audit(viewport, `investigation-${path.slug}`, (page, capture) => captureInvestigation(page, capture, path, 1));
    }
  }
}
