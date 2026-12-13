import { expect, test } from "./fixtures/guarded-page";
import AxeBuilder from "@axe-core/playwright";

import { assertNoScroll, openCase } from "./current-game";

test.describe("integrated investigation board", () => {
  for (const viewport of [
    { name: "desktop-wide", width: 1920, height: 1080 },
    { name: "wide", width: 1440, height: 900 },
    { name: "desktop", width: 1366, height: 768 },
    { name: "hd", width: 1280, height: 720 },
    { name: "laptop", width: 1024, height: 768 },
    { name: "tablet-portrait", width: 768, height: 1024 },
    { name: "phone", width: 390, height: 844 },
    { name: "phone-small", width: 375, height: 812 },
  ]) {
    test(`${viewport.name} preserves the board contract`, async ({ page }) => {
      await page.setViewportSize({ width: viewport.width, height: viewport.height });
      await openCase(page, 0, 1);
      await expect(page.locator(".board-hud__case h1")).toContainText("The Missing 120");
      await expect(page.locator("[data-region=BOARD_STATUS]")).not.toContainText("SCORE");
      await expect(page.locator(".board-hud__metric").filter({ hasText: "FRAUDS FOUND" })).toBeVisible();
      await expect(page.locator(".board-hud__metric").filter({ hasText: "TIME REMAINING" })).toBeVisible();
      await expect(page.locator(".board-hud__metric").filter({ hasText: "FIELD FUNDS" })).toBeVisible();
      await expect(page.locator(".board-radio")).toHaveAttribute("data-radio-state", "off");
      await expect(page.getByRole("button", { name: "Turn radio on" })).toBeVisible();
      await expect(page.locator(".typewriter-engine")).toHaveCount(3);
      await expect(page.locator("section.board-graph-region")).toBeVisible();
      await expect(page.locator(".graph-canvas")).toBeVisible();
      const radioBox = await page.locator(".board-radio").boundingBox();
      const dossierBox = await page.locator(".board-graph-dossier").boundingBox();
      const controlsBox = await page.locator(".board-graph-surface .graph-controls").boundingBox();
      const dossierToggleBox = await page.getByRole("button", { name: "Hide dossier" }).boundingBox();
      const surfaceBox = await page.locator(".board-graph-surface").boundingBox();
      const canvasBox = await page.locator(".board-graph-surface .graph-canvas").boundingBox();
      const inspectorBox = await page.locator(".board-graph-surface .graph-inspector").boundingBox();
      const legendBox = await page.locator(".board-graph-surface .graph-legend").boundingBox();
      const minimapBox = await page.locator(".board-graph-surface .graph-minimap").boundingBox();
      const toolbarActionBoxes = await page.locator(".board-graph-surface .graph-toolbar__actions button").evaluateAll((buttons) => buttons.map((button) => {
        const box = button.getBoundingClientRect();
        return { x: box.x, y: box.y, right: box.right, bottom: box.bottom, width: box.width, height: box.height };
      }));
      expect(radioBox).not.toBeNull();
      expect(dossierBox).not.toBeNull();
      expect(controlsBox).not.toBeNull();
      expect(dossierToggleBox).not.toBeNull();
      expect(surfaceBox).not.toBeNull();
      expect(canvasBox).not.toBeNull();
      expect(inspectorBox).not.toBeNull();
      expect(legendBox).not.toBeNull();
      expect(minimapBox).not.toBeNull();
      expect(toolbarActionBoxes).toHaveLength(3);
      if (surfaceBox) {
        for (const actionBox of toolbarActionBoxes) {
          expect(actionBox.width).toBeGreaterThan(0);
          expect(actionBox.height).toBeGreaterThan(0);
          expect(actionBox.x).toBeGreaterThanOrEqual(surfaceBox.x - 1);
          expect(actionBox.right).toBeLessThanOrEqual(surfaceBox.x + surfaceBox.width + 1);
          expect(actionBox.y).toBeGreaterThanOrEqual(surfaceBox.y - 1);
          expect(actionBox.bottom).toBeLessThanOrEqual(surfaceBox.y + surfaceBox.height + 1);
        }
      }
      const overlaps = (a: NonNullable<typeof canvasBox>, b: NonNullable<typeof canvasBox>) =>
        a.x < b.x + b.width && a.x + a.width > b.x && a.y < b.y + b.height && a.y + a.height > b.y;
      if (radioBox && dossierBox && controlsBox && dossierToggleBox) {
        const separated = radioBox.x + radioBox.width <= dossierBox.x || dossierBox.x + dossierBox.width <= radioBox.x || radioBox.y + radioBox.height <= dossierBox.y || dossierBox.y + dossierBox.height <= radioBox.y;
        expect(separated).toBe(true);
        const toggleOverlapsControls = !(dossierToggleBox.x + dossierToggleBox.width <= controlsBox.x || controlsBox.x + controlsBox.width <= dossierToggleBox.x || dossierToggleBox.y + dossierToggleBox.height <= controlsBox.y || controlsBox.y + controlsBox.height <= dossierToggleBox.y);
        expect(toggleOverlapsControls).toBe(false);
        expect(controlsBox.width).toBeGreaterThan(0);
        expect(controlsBox.height).toBeGreaterThan(0);
        expect(controlsBox.x + controlsBox.width).toBeLessThanOrEqual(viewport.width + 1);
        expect(controlsBox.y + controlsBox.height).toBeLessThanOrEqual(viewport.height + 1);
      }
      if (canvasBox && inspectorBox && legendBox && minimapBox) {
        expect(overlaps(canvasBox, inspectorBox)).toBe(false);
        expect(overlaps(inspectorBox, legendBox)).toBe(false);
        expect(overlaps(legendBox, minimapBox)).toBe(false);
        if (dossierToggleBox) {
          expect(overlaps(dossierToggleBox, legendBox)).toBe(false);
          expect(overlaps(dossierToggleBox, minimapBox)).toBe(false);
        }
      }
      if (controlsBox) {
        for (const actionBox of toolbarActionBoxes) {
          expect(overlaps({ x: actionBox.x, y: actionBox.y, width: actionBox.width, height: actionBox.height }, controlsBox)).toBe(false);
        }
      }
      const controlsNodeOverlapCount = await page.evaluate(() => {
        const controls = document.querySelector(".graph-controls")?.getBoundingClientRect();
        if (!controls) return -1;
        const overlapsNode = (node: DOMRect) => controls.left < node.right && controls.right > node.left && controls.top < node.bottom && controls.bottom > node.top;
        return [...document.querySelectorAll(".graph-node")].filter((element) => overlapsNode(element.getBoundingClientRect())).length;
      });
      expect(controlsNodeOverlapCount).toBe(0);
      await assertNoScroll(page);
      expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
      await page.reload();
      await expect(page.locator("main.board-shell")).toBeVisible();
    });
  }

  test("remains usable when decorative board art fails", async ({ page }) => {
    await page.route("**/assets/board/**", (route) => route.fulfill({ status: 404, body: "missing" }));
    await openCase(page, 0, 1);
    await expect(page.locator("section.board-graph-region")).toBeVisible();
    await expect(page.locator(".graph-canvas")).toBeVisible();
  });

  test("supports the populated graph investigation contract", async ({ page }) => {
    await openCase(page, 0, 2);
    await expect(page.locator(".graph-canvas")).toBeVisible();
    await expect(page.getByText(/Select a node or relationship/i)).toBeVisible();
    await page.getByRole("button", { name: "Grid layout" }).click();
    await page.getByRole("button", { name: "Native layout" }).click();
    await page.getByRole("button", { name: "Circle layout" }).click();
    await assertNoScroll(page);
  });

  test("keeps the initial dense graph rows inside the investigation lane", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 1, 3);
    await expect(page.locator(".graph-node")).toHaveCount(140);
    const geometry = await page.evaluate(() => {
      const rect = (selector: string) => {
        const element = document.querySelector(selector);
        if (!element) return null;
        const box = element.getBoundingClientRect();
        return { top: box.top, bottom: box.bottom, left: box.left, right: box.right };
      };
      return {
        canvas: rect(".board-graph-surface .graph-canvas"),
        inspector: rect(".board-graph-surface .graph-inspector"),
        firstRows: [...document.querySelectorAll(".graph-node")].slice(0, 24).map((element) => {
          const box = element.getBoundingClientRect();
          return { top: box.top, bottom: box.bottom, left: box.left, right: box.right };
        }),
        bottomIntersections: [...document.querySelectorAll(".graph-node")].filter((element) => {
          const box = element.getBoundingClientRect();
          const canvas = document.querySelector(".board-graph-surface .graph-canvas")?.getBoundingClientRect();
          return Boolean(canvas && box.top < canvas.bottom && box.bottom > canvas.bottom);
        }).length,
      };
    });
    expect(geometry.canvas).not.toBeNull();
    expect(geometry.inspector).not.toBeNull();
    if (!geometry.canvas || !geometry.inspector) return;
    expect(geometry.canvas.bottom).toBeLessThanOrEqual(geometry.inspector.top + 1);
    for (const node of geometry.firstRows) {
      expect(node.top).toBeGreaterThanOrEqual(geometry.canvas.top - 1);
      expect(node.bottom).toBeLessThanOrEqual(geometry.canvas.bottom + 1);
    }
    expect(geometry.bottomIntersections).toBe(0);
  });

  test("keeps the 180-node ledger graph between readable lane rows", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 2, 1);
    await expect(page.locator(".graph-node")).toHaveCount(180);
    const geometry = await page.evaluate(() => {
      const canvas = document.querySelector(".board-graph-surface .graph-canvas")?.getBoundingClientRect();
      if (!canvas) return { canvas: null, clipped: 0 };
      const clipped = [...document.querySelectorAll<HTMLElement>(".graph-node")].filter((element) => {
        const box = element.getBoundingClientRect();
        return box.right > canvas.left && box.left < canvas.right && box.bottom > canvas.top && box.top < canvas.bottom && (box.top < canvas.top - 1 || box.bottom > canvas.bottom + 1);
      }).length;
      return { canvas: { top: canvas.top, bottom: canvas.bottom }, clipped };
    });
    expect(geometry.canvas).not.toBeNull();
    expect(geometry.clipped).toBe(0);
  });

  test("keeps the 120-node executive graph between readable lane rows", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 1, 2);
    await expect(page.locator(".graph-node")).toHaveCount(120);
    await page.locator(".graph-node").first().press("Enter");
    await expect(page.locator(".graph-expand-action")).toBeVisible();
    await page.locator(".graph-expand-action").click();
    await expect(page.locator("[data-edge-id]")).not.toHaveCount(0, { timeout: 30_000 });
    expect(await page.locator(".graph-node").count()).toBeGreaterThan(120);
    const geometry = await page.evaluate(() => {
      const canvas = document.querySelector(".board-graph-surface .graph-canvas")?.getBoundingClientRect();
      if (!canvas) return { canvas: null, clipped: 0 };
      const clipped = [...document.querySelectorAll<HTMLElement>(".graph-node")].filter((element) => {
        const box = element.getBoundingClientRect();
        return box.right > canvas.left && box.left < canvas.right && box.bottom > canvas.top && box.top < canvas.bottom && (box.top < canvas.top - 1 || box.bottom > canvas.bottom + 1);
      }).length;
      return { canvas: { top: canvas.top, bottom: canvas.bottom }, clipped };
    });
    expect(geometry.canvas).not.toBeNull();
    expect(geometry.clipped).toBe(0);
  });

  test("re-seeds the virtual grid when a node expansion changes the graph", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 2, 3);
    const beforeCount = await page.locator(".graph-node").count();
    await page.locator(".graph-node").first().press("Enter");
    await expect(page.locator(".graph-expand-action")).toBeVisible();
    await page.locator(".graph-expand-action").first().click({ force: true });
    await expect(page.locator("[data-edge-id]")).not.toHaveCount(0, { timeout: 30_000 });
    const geometry = await page.evaluate(() => {
      const canvas = document.querySelector(".board-graph-surface .graph-canvas")?.getBoundingClientRect();
      const clippedVisibleNodes = [...document.querySelectorAll<HTMLElement>(".graph-node")].filter((element) => {
        if (!canvas) return false;
        const box = element.getBoundingClientRect();
        const intersectsCanvas = box.right > canvas.left && box.left < canvas.right && box.bottom > canvas.top && box.top < canvas.bottom;
        return intersectsCanvas && (
          box.top < canvas.top - 1 ||
          box.bottom > canvas.bottom + 1 ||
          box.left < canvas.left - 1 ||
          box.right > canvas.right + 1
        );
      }).length;
      return {
        nodeCount: document.querySelectorAll(".graph-node").length,
        clippedVisibleNodes,
      };
    });
    expect(geometry.nodeCount).toBeGreaterThan(beforeCount);
    expect(geometry.clippedVisibleNodes).toBe(0);
  });

  test("keeps a selected very-dense node inside the graph lane", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 2, 3);
    await expect(page.locator(".graph-node")).toHaveCount(240);
    await page.locator(".graph-node").first().press("Enter");
    const expand = page.locator(".graph-expand-action").first();
    if (await expand.count()) {
      await expand.click({ force: true });
      await expect(page.locator("[data-edge-id]")).not.toHaveCount(0, { timeout: 30_000 });
    }
    await page.locator("[data-edge-id]").first().click({ force: true });
    await page.locator("[data-edge-id]").first().press("Enter");
    await page.locator(".graph-node").first().press("Enter");
    await expect(page.locator(".graph-fraud-action")).toBeVisible();
    await page.locator(".graph-fraud-action").click();
    const geometry = await page.evaluate(() => {
      const canvas = document.querySelector(".board-graph-surface .graph-canvas")?.getBoundingClientRect();
      const selected = document.querySelector<HTMLElement>(".graph-node--selected")?.getBoundingClientRect();
      if (!canvas || !selected) return { canvas: null, selected: null };
      return {
        canvas: { left: canvas.left, right: canvas.right, top: canvas.top, bottom: canvas.bottom },
        selected: { left: selected.left, right: selected.right, top: selected.top, bottom: selected.bottom },
      };
    });
    expect(geometry.canvas).not.toBeNull();
    expect(geometry.selected).not.toBeNull();
    if (!geometry.canvas || !geometry.selected) return;
    expect(geometry.selected.left).toBeGreaterThanOrEqual(geometry.canvas.left - 1);
    expect(geometry.selected.right).toBeLessThanOrEqual(geometry.canvas.right + 1);
    expect(geometry.selected.top).toBeGreaterThanOrEqual(geometry.canvas.top - 1);
    expect(geometry.selected.bottom).toBeLessThanOrEqual(geometry.canvas.bottom + 1);
  });

  test("keeps the fraud action actionable after an edge-fit node reselection", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 0, 3);
    const nodes = page.locator("[data-node-id]");
    const count = await nodes.count();
    const candidates = [...new Set([
      ...Array.from({ length: Math.min(12, count) }, (_, index) => index),
      ...Array.from({ length: Math.ceil(Math.min(300, count) / 10) }, (_, index) => index * 10),
      Math.floor(count * .25), Math.floor(count * .5), Math.floor(count * .75), count - 1,
    ])].filter((index) => index >= 0 && index < count);
    let expanded = false;
    for (const index of candidates) {
      await nodes.nth(index).press("Enter");
      const expand = page.locator(".graph-expand-action").first();
      if (!(await expand.count())) continue;
      await expand.click({ force: true });
      try {
        await expect(page.locator("[data-edge-id]")).not.toHaveCount(0, { timeout: 5_000 });
        expanded = true;
        break;
      } catch {
        // Continue through the same candidate set as the player engine.
      }
    }
    expect(expanded).toBe(true);
    await page.locator("[data-edge-id]").first().click({ force: true });
    await page.locator("[data-edge-id]").first().press("Enter");
    await page.locator("#genie-command").fill("How many records are there?");
    await page.locator("#genie-command").press("Enter");
    await expect(page.getByText(/record_count=/).first()).toBeVisible({ timeout: 30_000 });
    await page.locator("[data-node-id]").first().press("Enter");
    const fraudAction = page.locator(".graph-fraud-action").first();
    await expect(fraudAction).toBeVisible();
    const fraudBox = await fraudAction.boundingBox();
    expect(fraudBox).not.toBeNull();
    if (fraudBox) await page.mouse.move(fraudBox.x + fraudBox.width / 2, fraudBox.y + fraudBox.height / 2, { steps: 12 });
    await fraudAction.click({ delay: 52 });
    await expect(fraudAction).toHaveClass(/is-marked/);
  });

  test("keeps an expanded medium graph in readable collision-safe rows", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 3, 2);
    await page.locator(".graph-node").first().click();
    await expect(page.locator(".graph-expand-action")).toBeVisible();
    await page.locator(".graph-expand-action").click();
    await expect(page.locator(".graph-node").nth(2)).toBeVisible({ timeout: 30_000 });
    expect(await page.locator(".graph-node").count()).toBeGreaterThan(2);

    const geometry = await page.evaluate(() => {
      const nodes = [...document.querySelectorAll<SVGGElement>(".graph-node")];
      const centers = nodes.map((node) => {
        const box = node.getBoundingClientRect();
        return { x: box.left + box.width / 2, y: box.top + box.height / 2 };
      });
      const rows: number[] = [];
      for (const center of centers.map((point) => point.y).sort((a, b) => a - b)) {
        if (!rows.some((row) => Math.abs(row - center) <= 8)) rows.push(center);
      }
      let minimumDistance = Number.POSITIVE_INFINITY;
      for (let first = 0; first < centers.length; first += 1) {
        for (let second = first + 1; second < centers.length; second += 1) {
          minimumDistance = Math.min(
            minimumDistance,
            Math.hypot(centers[first].x - centers[second].x, centers[first].y - centers[second].y),
          );
        }
      }
      return { rows: rows.length, minimumDistance };
    });
    expect(geometry.rows).toBeGreaterThanOrEqual(3);
    expect(geometry.minimumDistance).toBeGreaterThan(24);
  });

  test("keeps compact graph labels clear of the lane edges", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 0, 1);
    await expect(page.locator(".graph-node")).toHaveCount(10);
    const geometry = await page.evaluate(() => {
      const rect = (selector: string) => {
        const element = document.querySelector(selector);
        if (!element) return null;
        const box = element.getBoundingClientRect();
        return { top: box.top, bottom: box.bottom, left: box.left, right: box.right };
      };
      return {
        canvas: rect(".board-graph-surface .graph-canvas"),
        inspector: rect(".board-graph-surface .graph-inspector"),
        firstRows: [...document.querySelectorAll(".graph-node")].slice(0, 8).map((element) => {
          const box = element.getBoundingClientRect();
          const label = element.querySelector(".graph-node-label")?.getBoundingClientRect();
          return {
            box: { top: box.top, bottom: box.bottom, left: box.left, right: box.right },
            label: label && { top: label.top, bottom: label.bottom, left: label.left, right: label.right },
          };
        }),
      };
    });
    expect(geometry.canvas).not.toBeNull();
    expect(geometry.inspector).not.toBeNull();
    if (!geometry.canvas || !geometry.inspector) return;
    expect(geometry.canvas.bottom).toBeLessThanOrEqual(geometry.inspector.top + 1);
    for (const node of geometry.firstRows) {
      expect(node.box.left).toBeGreaterThanOrEqual(geometry.canvas.left - 1);
      expect(node.box.bottom).toBeLessThanOrEqual(geometry.canvas.bottom + 1);
      expect(node.label).not.toBeNull();
      if (!node.label) continue;
      expect(node.label.left).toBeGreaterThanOrEqual(geometry.canvas.left - 1);
      expect(node.label.right).toBeLessThanOrEqual(geometry.canvas.right + 1);
      expect(node.label.bottom).toBeLessThanOrEqual(geometry.canvas.bottom + 1);
    }
  });

  test("focuses selected relationship endpoints inside the graph lane", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await openCase(page, 0, 3);
    await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
    await page.getByRole("textbox", { name: "Genie command" }).fill("List all relationships using GraphFrames");
    await page.getByRole("button", { name: "Run Genie command" }).click();
    await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });

    const edge = page.locator("[data-edge-id]").first();
    await expect(edge).toHaveCount(1);
    await edge.click({ force: true });
    await edge.press("Enter");

    const geometry = await page.evaluate(() => {
      const canvas = document.querySelector(".board-graph-surface .graph-canvas")?.getBoundingClientRect();
      const selectedEdge = document.querySelector<HTMLElement>("[data-edge-id][aria-pressed='true']");
      const brightNodes = [...document.querySelectorAll<HTMLElement>(".graph-node")].filter((node) => !node.classList.contains("dimmed"));
      const intersects = (node: HTMLElement, edge: "top" | "bottom") => {
        if (!canvas) return false;
        const box = node.getBoundingClientRect();
        return edge === "top" ? box.top < canvas.top : box.bottom > canvas.bottom;
      };
      return {
        selected: selectedEdge?.dataset.edgeId ?? null,
        bright: brightNodes.length,
        topIntersections: brightNodes.filter((node) => intersects(node, "top")).length,
        bottomIntersections: brightNodes.filter((node) => intersects(node, "bottom")).length,
      };
    });

    expect(geometry.selected).toBeTruthy();
    expect(geometry.bright).toBeGreaterThanOrEqual(2);
    expect(geometry.topIntersections).toBe(0);
    expect(geometry.bottomIntersections).toBe(0);
    await expect(page.locator(".graph-context-panel")).toContainText("selected relationship");
  });

  test("completes the graph investigation loop from node dossier to working relationship", async ({ page }) => {
    await openCase(page, 0, 2);
    const nodes = page.locator(".graph-node");
    await expect(nodes).toHaveCount(20);

    await nodes.nth(0).click();
    await expect(page.locator(".graph-context-panel")).toContainText("selected node");
    await page.getByRole("button", { name: "Mark as fraud candidate" }).click();
    await expect(page.getByRole("button", { name: "Remove fraud mark" })).toBeVisible();
    await page.getByRole("button", { name: "Add to highlights" }).click();
    await expect(page.getByRole("button", { name: "Remove from highlights" })).toBeVisible();

    await page.getByRole("button", { name: "Relate nodes" }).click();
    await nodes.nth(0).click();
    await nodes.nth(1).click();
    await expect(page.locator(".graph-edge")).toHaveCount(1);
    await page.locator(".graph-edge").first().click();
    await expect(page.locator(".graph-context-panel")).toContainText("working relationship");
    await page.getByRole("button", { name: "Delete working relationship" }).click();
    await expect(page.locator(".graph-edge")).toHaveCount(0);

    await nodes.nth(0).click();
    await page.getByRole("button", { name: "Expand this node's published neighbourhood" }).click();
    await expect(page.locator(".graph-edge")).toHaveCount(21, { timeout: 30_000 });
    await expect(page.locator(".graph-context-panel")).toContainText("selected node");
  });

  test("starts with all case nodes and reveals relationships through the typewriter", async ({ page }) => {
    await openCase(page, 0, 2);
    const graphCanvas = page.locator(".graph-canvas");
    await expect(graphCanvas).toBeVisible();
    await expect(page.locator(".graph-edge")).toHaveCount(0);
    await expect(page.locator(".graph-toolbar")).toContainText("20 nodes · 0 rels");
    await expect(page.locator(".board-hud__metric").filter({ hasText: "TIME REMAINING" })).toContainText("20:00");
    await expect(page.locator(".board-hud__metric").filter({ hasText: "FIELD FUNDS" })).toContainText("9");

    await page.getByRole("button", { name: "GraphFrames, 1 coin, 1m" }).click();
    await page.getByRole("textbox", { name: "Genie command" }).fill("List all relationships using GraphFrames");
    await page.getByRole("button", { name: "Run Genie command" }).click();
    await expect(page.locator(".typewriter-line--graphframes")).toBeVisible({ timeout: 30_000 });
    // Playwright reports SVG <g> bounding boxes as hidden in this scaled canvas;
    // assert the rendered graph contract through the edge count and toolbar state.
    await expect(page.locator(".graph-edge")).not.toHaveCount(0, { timeout: 30_000 });
    await expect(page.locator(".graph-toolbar__meta")).not.toContainText("0 rels");
    await expect(page.locator(".board-hud__metric").filter({ hasText: "TIME REMAINING" })).toContainText("19:00");
    await expect(page.locator(".board-hud__metric").filter({ hasText: "FIELD FUNDS" })).toContainText("8");

    await page.getByRole("textbox", { name: "Genie command" }).fill("Tell me about the weather");
    await page.getByRole("button", { name: "Run Genie command" }).click();
    await expect(page.locator(".typewriter-line").filter({ hasText: "Tell me about the weather" })).toContainText("No he podido entender", { timeout: 30_000 });
    await expect(page.locator(".board-hud__metric").filter({ hasText: "TIME REMAINING" })).toContainText("19:00");
    await expect(page.locator(".board-hud__metric").filter({ hasText: "FIELD FUNDS" })).toContainText("8");
  });

  test("supports keyboard node selection and Escape-closing the investigation drawer on mobile", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await openCase(page, 1, 1);
    const node = page.locator(".graph-node").first();
    await node.focus();
    await page.keyboard.press("Enter");
    await expect(page.locator(".graph-context-panel")).toContainText("selected node");

    const openButton = page.getByRole("button", { name: "File investigation" });
    await openButton.click();
    const drawer = page.getByRole("dialog", { name: "File the investigation" });
    await expect(drawer).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(drawer).toBeHidden();
    await expect(openButton).toBeFocused();
  });

  test("can retract the dossier and collapse the complete graph legend", async ({ page }) => {
    await openCase(page, 0, 2);
    const dossier = page.locator("#graph-context-dossier");
    const dossierToggle = page.getByRole("button", { name: "Hide dossier" });
    await expect(dossier).toBeVisible();
    await dossierToggle.click();
    await expect(page.getByRole("button", { name: "Show dossier" })).toBeVisible();
    await expect(dossier).toBeHidden();
    await expect(page.locator(".board-graph-region")).toHaveClass(/dossier-collapsed/);

    const legendToggle = page.getByRole("button", { name: "Collapse graph legend" });
    await legendToggle.click();
    await expect(page.getByRole("button", { name: "Expand graph legend" })).toBeVisible();
    await expect(page.locator(".graph-legend__items")).toBeHidden();
  });
});
