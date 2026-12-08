import { test as base, expect } from "@playwright/test";

type GuardedEvent = { kind: string; detail: string };
type Matcher = RegExp | string;
type GuardState = { responses: Array<{ matcher: Matcher; status?: number }>; requestFailures: Array<{ matcher: Matcher; errorText?: string }>; console: Matcher[]; brokenImages: Matcher[] };
type GuardControls = { allowResponse: (matcher: Matcher, status?: number) => void; allowRequestFailure: (matcher: Matcher, errorText?: string) => void; allowConsole: (matcher: Matcher) => void; allowBrokenImage: (matcher: Matcher) => void };
const matches = (matcher: Matcher, value: string) => typeof matcher === "string" ? value.includes(matcher) : matcher.test(value);

export const test = base.extend<{ guard: GuardControls; guardState: GuardState }>({
  guardState: async ({}, use) => use({ responses: [], requestFailures: [], console: [], brokenImages: [] }),
  guard: async ({ guardState }, use) => use({
    allowResponse: (matcher, status) => guardState.responses.push({ matcher, status }),
    allowRequestFailure: (matcher, errorText) => guardState.requestFailures.push({ matcher, errorText }),
    allowConsole: (matcher) => guardState.console.push(matcher),
    allowBrokenImage: (matcher) => guardState.brokenImages.push(matcher),
  }),
  page: async ({ page, guardState }, use, testInfo) => {
    const failures: GuardedEvent[] = [];
    const record = (kind: string, detail: string) => failures.push({ kind, detail });
    page.on("console", (message) => { if ((message.type() === "error" || message.type() === "warning") && !guardState.console.some((matcher) => matches(matcher, message.text()))) record(`console.${message.type()}`, message.text()); });
    page.on("pageerror", (error) => record("pageerror", error.message));
    page.on("requestfailed", (request) => { const errorText = request.failure()?.errorText ?? "unknown"; const allowed = /ERR_ABORTED/i.test(errorText) || guardState.requestFailures.some(({ matcher, errorText: expected }) => matches(matcher, request.url()) && (!expected || matches(expected, errorText))); if (!allowed) record("requestfailed", `${request.method()} ${request.url()} :: ${errorText}`); });
    page.on("response", (response) => { const allowed = guardState.responses.some(({ matcher, status }) => matches(matcher, response.url()) && (status === undefined || status === response.status())); if (response.status() >= 400 && !allowed) record(`http.${response.status()}`, `${response.request().method()} ${response.url()}`); });
    await use(page);
    const brokenImages = await page.evaluate(() => Array.from(document.images).filter((image) => image.complete && image.currentSrc && image.naturalWidth === 0).map((image) => image.currentSrc || image.src));
    for (const src of brokenImages) if (!guardState.brokenImages.some((matcher) => matches(matcher, src))) record("broken-image", src);
    if (failures.length > 0) throw new Error(`Guarded page detected browser failures in ${testInfo.title}:\n${failures.map(({ kind, detail }) => `${kind}: ${detail}`).join("\n")}`);
  },
});

export { expect };
