import { test as base, expect } from "@playwright/test";

type GuardedEvent = { kind: string; detail: string };

export const test = base.extend({
  page: async ({ page }, use, testInfo) => {
    const failures: GuardedEvent[] = [];
    const record = (kind: string, detail: string) => failures.push({ kind, detail });

    page.on("console", (message) => {
      if (message.type() === "error" || message.type() === "warning") {
        // Chromium emits a duplicate console error for a resource failure;
        // requestfailed/response below retain the URL-aware evidence.
        if (/^Failed to load resource:/.test(message.text())) return;
        record(`console.${message.type()}`, message.text());
      }
    });
    page.on("pageerror", (error) => record("pageerror", error.message));
    page.on("requestfailed", (request) => {
      const url = request.url();
      const errorText = request.failure()?.errorText ?? "unknown";
      const optionalMediaAbort = /\/assets\/(?:audio|board|legacy\/selection|comics)\//.test(url)
        && (errorText === "net::ERR_ABORTED" || errorText === "net::ERR_FAILED");
      if (!optionalMediaAbort) record("requestfailed", `${request.method()} ${url} :: ${errorText}`);
    });
    page.on("response", (response) => {
      const url = response.url();
      const optionalDecorativeAsset = /\/assets\/(?:board|legacy\/selection|comics)\//.test(url);
      if (response.status() >= 400 && !optionalDecorativeAsset) record(`http.${response.status()}`, `${response.request().method()} ${url}`);
    });

    await use(page);

    // A test may finish immediately after an awaited reload. Let that navigation
    // settle before the guard reads the DOM; otherwise teardown races the page
    // context and reports a false failure instead of the browser evidence.
    await page.waitForLoadState("domcontentloaded").catch(() => undefined);
    if (page.isClosed()) return;
    let brokenImages: string[] = [];
    try {
      brokenImages = await page.evaluate(() => Array.from(document.images)
        .filter((image) => !image.dataset.optionalAsset && image.complete && image.currentSrc && image.naturalWidth === 0)
        .map((image) => image.currentSrc || image.src));
    } catch (error) {
      if (!/Execution context was destroyed|navigation/i.test(String(error)) || page.isClosed()) throw error;
      await page.waitForLoadState("domcontentloaded").catch(() => undefined);
      brokenImages = await page.evaluate(() => Array.from(document.images)
        .filter((image) => !image.dataset.optionalAsset && image.complete && image.currentSrc && image.naturalWidth === 0)
        .map((image) => image.currentSrc || image.src));
    }
    for (const src of brokenImages) record("broken-image", src);

    if (failures.length > 0) {
      const details = failures.map(({ kind, detail }) => `${kind}: ${detail}`).join("\n");
      throw new Error(`Guarded page detected browser failures in ${testInfo.title}:\n${details}`);
    }
  }
});

export { expect };
