import { test as base, expect } from "@playwright/test";

type GuardedEvent = { kind: string; detail: string };

export const test = base.extend({
  page: async ({ page }, use, testInfo) => {
    const failures: GuardedEvent[] = [];
    const record = (kind: string, detail: string) => failures.push({ kind, detail });

    page.on("console", (message) => {
      if (message.type() === "error" || message.type() === "warning") record(`console.${message.type()}`, message.text());
    });
    page.on("pageerror", (error) => record("pageerror", error.message));
    page.on("requestfailed", (request) => record("requestfailed", `${request.method()} ${request.url()} :: ${request.failure()?.errorText ?? "unknown"}`));
    page.on("response", (response) => {
      if (response.status() >= 400) record(`http.${response.status()}`, `${response.request().method()} ${response.url()}`);
    });

    await use(page);

    const brokenImages = await page.evaluate(() => Array.from(document.images)
      .filter((image) => image.complete && image.currentSrc && image.naturalWidth === 0)
      .map((image) => image.currentSrc || image.src));
    for (const src of brokenImages) record("broken-image", src);

    if (failures.length > 0) {
      const details = failures.map(({ kind, detail }) => `${kind}: ${detail}`).join("\n");
      throw new Error(`Guarded page detected browser failures in ${testInfo.title}:\n${details}`);
    }
  }
});

export { expect };
