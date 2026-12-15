import { expect, test } from "./fixtures/guarded-page";

import { PATHS, assertNoScroll, openCase, openResolutionLedger, submitFirstEvidence } from "./current-game";

type Strategy = (page: Parameters<typeof openCase>[0]) => Promise<void>;

const strategies: Array<{ name: string; pathIndex: number; caseIndex: number; play: Strategy }> = [
  { name: "minimal evidence", pathIndex: 0, caseIndex: 1, play: async () => {} },
  {
    name: "GraphFrames first",
    pathIndex: 0,
    caseIndex: 2,
    play: async (page) => {
      await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
      await page.getByRole("textbox", { name: "Genie command" }).fill("List all relationships using GraphFrames");
      await page.getByRole("button", { name: "Run Genie command" }).click();
      await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });
    },
  },
  {
    name: "Zingg first",
    pathIndex: 0,
    caseIndex: 3,
    play: async (page) => {
      await page.getByRole("button", { name: "Zingg, 2 coins, 2m" }).click();
      await page.getByRole("textbox", { name: "Genie command" }).fill("List all records using Zingg");
      await page.getByRole("button", { name: "Run Genie command" }).click();
      await expect(page.locator(".typewriter-line--zingg")).toBeVisible({ timeout: 30_000 });
    },
  },
  {
    name: "fraud candidate",
    pathIndex: 1,
    caseIndex: 1,
    play: async (page) => {
      await page.locator(".graph-node").first().click();
      await page.getByRole("button", { name: "Mark as fraud candidate" }).click();
      await expect(page.getByRole("button", { name: "Remove fraud mark" })).toBeVisible();
    },
  },
  {
    name: "manual relationship",
    pathIndex: 1,
    caseIndex: 2,
    play: async (page) => {
      const nodes = page.locator(".graph-node");
      await page.getByRole("button", { name: "Relate nodes" }).click();
      await nodes.nth(0).click();
      await nodes.nth(1).click();
      await expect(page.locator(".graph-edge")).toHaveCount(1);
    },
  },
  {
    name: "neighbourhood expansion",
    pathIndex: 1,
    caseIndex: 3,
    play: async (page) => {
      await page.locator(".graph-node").first().click();
      await page.getByRole("button", { name: "Expand this node's published neighbourhood" }).click();
      await expect(page.locator(".graph-edge")).not.toHaveCount(0, { timeout: 30_000 });
    },
  },
  {
    name: "recover wrong intent",
    pathIndex: 2,
    caseIndex: 1,
    play: async (page) => {
      const input = page.getByRole("textbox", { name: "Genie command" });
      const run = page.getByRole("button", { name: "Run Genie command" });
      await input.fill("Tell me about the weather");
      await run.click();
      await expect(page.locator(".typewriter-line").filter({ hasText: "Tell me about the weather" })).toContainText("No he podido entender", { timeout: 30_000 });
      await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
      await input.fill("List all relationships using GraphFrames");
      await run.click();
      await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });
    },
  },
  {
    name: "radio-assisted investigation",
    pathIndex: 2,
    caseIndex: 2,
    play: async (page) => {
      await page.getByRole("button", { name: "Turn radio on" }).click();
      await expect(page.getByRole("button", { name: "Turn radio off" })).toBeVisible();
      await page.getByRole("button", { name: "Turn radio off" }).click();
      await expect(page.getByRole("button", { name: "Turn radio on" })).toBeVisible();
    },
  },
  {
    name: "keyboard and modal recovery",
    pathIndex: 3,
    caseIndex: 1,
    play: async (page) => {
      const node = page.locator(".graph-node").first();
      await node.focus();
      await page.keyboard.press("Enter");
      await expect(page.locator(".graph-context-panel")).toContainText("selected node");
      const openButton = page.getByRole("button", { name: "File investigation" });
      await openButton.click();
      await expect(page.getByRole("dialog", { name: "File the investigation" })).toBeVisible();
      await page.keyboard.press("Escape");
      await expect(page.getByRole("dialog", { name: "File the investigation" })).toBeHidden();
      await expect(openButton).toBeFocused();
    },
  },
  {
    name: "reload before filing and ledger recovery",
    pathIndex: 3,
    caseIndex: 2,
    play: async (page) => {
      await page.reload();
      await expect(page.locator("main.board-shell")).toBeVisible();
      await assertNoScroll(page);
    },
  },
];

for (const strategy of strategies) {
  test(`complete game: ${strategy.name}`, async ({ page }) => {
    test.setTimeout(120_000);
    await openCase(page, strategy.pathIndex, strategy.caseIndex);
    await expect(page.locator(".graph-canvas")).toBeVisible();
    await assertNoScroll(page);
    await strategy.play(page);
    await submitFirstEvidence(page);
    await expect(page.locator("#resolution-title")).not.toHaveText("");
    const ledger = await openResolutionLedger(page);
    await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();
    await expect(ledger).toBeVisible();
    await page.reload();
    await expect(page.locator("#resolution-title")).toBeVisible();
    const reloadedLedger = await openResolutionLedger(page);
    await expect(page.getByRole("heading", { name: "Investigation ledger" })).toBeVisible();
    await expect(reloadedLedger).toBeVisible();
  });
}
