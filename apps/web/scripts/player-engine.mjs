#!/usr/bin/env node

import { appendFileSync, mkdirSync, mkdtempSync, readFileSync } from "node:fs";
import { execFile } from "node:child_process";
import { createServer } from "node:http";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { tmpdir } from "node:os";
import { chromium } from "@playwright/test";

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const WEB_DIR = resolve(SCRIPT_DIR, "..");
const REPO_DIR = resolve(WEB_DIR, "..", "..");
const ENGINE_DIR = resolve(WEB_DIR, "player-engine");
const CASE_CATALOG = resolve(ENGINE_DIR, "cases.json");

const PROFILES = {
  novice_slow: { before: [900, 1800], after: [500, 1200], hover: 700, type: 95 },
  novice_normal: { before: [500, 1200], after: [350, 800], hover: 500, type: 65 },
  novice_impulsive: { before: [180, 600], after: [120, 400], hover: 180, type: 35 },
  methodical: { before: [1200, 2400], after: [800, 1500], hover: 900, type: 105 },
};

const SPEEDS = {
  slow: 1.35,
  normal: 1,
  fast: 0.65,
};
const MAX_SCREENSHOTS = 10;

const PATH_TARGETS = {
  academy: "button.selection-hotspot--detective-academy",
  puppy: "button.selection-hotspot--puppy",
  adult: "button.selection-hotspot--adult-dog",
  senior: "button.selection-hotspot--senior-dog",
};

function parseArgs(argv) {
  const args = {
    baseUrl: process.env.FGA_E2E_BASE_URL || "http://127.0.0.1:8000",
    scenario: null,
    caseId: "ACADEMY_T01",
    cases: [],
    all: false,
    profile: "novice_slow",
    speed: "normal",
    channel: "chrome",
    port: 8787,
    headed: true,
    autoplay: false,
    openPanel: true,
    recordVideo: false,
    screenshots: false,
    exitOnComplete: false,
    seed: 20261207,
  };
  for (let index = 0; index < argv.length; index += 1) {
    const value = argv[index];
    const next = argv[index + 1];
    if (value === "--base-url") args.baseUrl = next;
    if (value === "--scenario") args.scenario = resolve(process.cwd(), next);
    if (value === "--case") args.caseId = next;
    if (value === "--cases") args.cases = String(next).split(",").map((item) => item.trim()).filter(Boolean);
    if (value === "--all") args.all = true;
    if (value === "--profile") args.profile = next;
    if (value === "--speed") args.speed = next;
    if (value === "--channel") args.channel = next;
    if (value === "--port") args.port = Number(next);
    if (value === "--seed") args.seed = Number(next);
    if (value === "--autoplay") args.autoplay = true;
    if (value === "--record-video") args.recordVideo = true;
    if (value === "--screenshots") args.screenshots = true;
    if (value === "--exit-on-complete") args.exitOnComplete = true;
    if (value === "--headless") args.headed = false;
    if (value === "--no-open-panel") args.openPanel = false;
    index += value.startsWith("--") && next && !next.startsWith("--") ? 1 : 0;
  }
  if (!PROFILES[args.profile]) throw new Error("Unknown profile: " + args.profile);
  if (!SPEEDS[args.speed]) throw new Error("Unknown speed: " + args.speed);
  return args;
}

function printHelp() {
  console.log(`FGA Player Engine

Usage: node apps/web/scripts/player-engine.mjs [options]

Options:
  --case <id>                 Run one catalog case (default: ACADEMY_T01)
  --cases <id,id,...>         Run selected catalog cases
  --all                       Run all complete catalog cases
  --profile <name>            novice_slow, novice_normal, novice_impulsive, methodical
  --speed <name>              slow, normal, fast
  --seed <number>             Reproducible movement and screenshot selection seed
  --autoplay                  Start the scenario automatically
  --exit-on-complete          Exit 0 on success and 1 on scenario failure
  --headless                  Run Chrome headlessly
  --no-open-panel             Do not open the visual control panel
  --screenshots               Enable bounded gameplay screenshots
  --record-video              Record the gameplay session
  --base-url <url>            Local game URL (default: http://127.0.0.1:8000)
  --help                      Show this help without starting Chrome
`);
}

function randomBetween(random, range) {
  return Math.round(range[0] + (range[1] - range[0]) * random());
}

function createRandom(seed) {
  let state = Math.abs(seed) || 1;
  return () => {
    state = (state * 1664525 + 1013904223) % 4294967296;
    return state / 4294967296;
  };
}

function sleep(milliseconds) {
  return new Promise((resolvePromise) => setTimeout(resolvePromise, milliseconds));
}

function targetLocator(page, target) {
  if (!target) throw new Error("An action target is required");
  if (typeof target === "object") {
    if (target.role) return page.getByRole(target.role, { name: target.name, exact: target.exact });
    if (target.text) return page.getByText(target.text, { exact: target.exact });
    if (target.css) return page.locator(target.css);
  }
  const value = String(target);
  const known = {
    launch_gate: "button.launch-gate__button",
    choose_paths: "a",
    path_academy: PATH_TARGETS.academy,
    path_puppy: PATH_TARGETS.puppy,
    path_adult: PATH_TARGETS.adult,
    path_senior: PATH_TARGETS.senior,
    case_1: "button.selection-hotspot--case-1",
    case_2: "button.selection-hotspot--case-2",
    case_3: "button.selection-hotspot--case-3",
    case_4: "button.selection-hotspot--case-4",
    board: "main.board-shell",
    graph: ".graph-canvas",
    typewriter: "[data-region='TYPEWRITER_CONTROLS']",
    resolution: "#resolution-title",
    resolution_ledger: "summary",
  };
  if (known[value]) {
    if (value === "choose_paths") return page.getByRole("link", { name: /choose your trench coat/i });
    if (value === "resolution_ledger") return page.locator("details.resolution-utility").filter({ hasText: "Investigation ledger" }).locator("summary");
    return page.locator(known[value]);
  }
  if (value.startsWith("css:")) return page.locator(value.slice(4));
  if (value.startsWith("text:")) return page.getByText(value.slice(5));
  if (value.startsWith("role:")) {
    const parts = value.slice(5).split("|");
    return page.getByRole(parts[0], { name: parts[1] });
  }
  return page.locator(value);
}

function loadCaseCatalog() {
  return JSON.parse(readFileSync(CASE_CATALOG, "utf8"));
}

function caseSteps(caseDefinition) {
  const pathTarget = "path_" + caseDefinition.pathKey;
  const graphFraudSteps = caseDefinition.id === "ACADEMY_T01"
    ? [
      { action: "click", target: "#genie-command", caseId: caseDefinition.id, why: "Return to the typewriter for a local graph command." },
      { action: "type", text: "MARK FRAUD T1-P-BUSTER", caseId: caseDefinition.id, why: "Mark the suspected actor from the typewriter." },
      { action: "press", key: "Enter", caseId: caseDefinition.id, why: "Apply the fraud mark to the board graph." },
    ]
    : [
      { action: "press", target: "css:[data-node-id]", first: true, key: "Enter", caseId: caseDefinition.id, why: "Focus and select a visible graph node for the fraud candidate." },
      { action: "click", target: "css:.graph-fraud-action", first: true, caseId: caseDefinition.id, why: "Mark the selected graph node as a fraud candidate." },
    ];
  const steps = [
    { action: "mark", caseId: caseDefinition.id, why: "Start an independent case from a clean page." },
    { action: "open", url: "/", caseId: caseDefinition.id, why: "Start as a new player from the landing screen." },
    { action: "observe", ms: 1500, caseId: caseDefinition.id, why: "Read the launch gate and discover how to enter the game." },
    { action: "click", target: "launch_gate", caseId: caseDefinition.id, why: "Enter the main experience through the visible control." },
    { action: "observe", ms: 1200, caseId: caseDefinition.id, why: "Allow human reading time for the transition and clues." },
    { action: "wait_for", target: `css:${PATH_TARGETS[caseDefinition.pathKey]}`, timeout: 15000, caseId: caseDefinition.id, why: "Confirm the path catalogue is visible after entering through the launch gate." },
    { action: "observe", ms: 1400, caseId: caseDefinition.id, why: "Inspect the four paths before deciding." },
    { action: "move", target: pathTarget, caseId: caseDefinition.id, why: "Move the cursor to the selected case path." },
    { action: "hover", target: pathTarget, caseId: caseDefinition.id, why: "Check the path highlight and interactive area." },
    { action: "click", target: pathTarget, caseId: caseDefinition.id, why: "Select the correct path for this independent case." },
    { action: "observe", ms: 1400, caseId: caseDefinition.id, why: "Read the case selection screen." },
    { action: "move", target: "case_" + caseDefinition.caseIndex, caseId: caseDefinition.id, why: "Locate the case file visually." },
    { action: "hover", target: "case_" + caseDefinition.caseIndex, caseId: caseDefinition.id, why: "Check the case hover state before opening it." },
    { action: "click", target: "case_" + caseDefinition.caseIndex, caseId: caseDefinition.id, why: "Open the selected case file through the UI." },
    { action: "wait_for", target: "text:Press Escape to skip the comic.", caseId: caseDefinition.id, why: "Wait for the opening comic to be ready." },
    { action: "observe", ms: 900, caseId: caseDefinition.id, why: "Read the first panel before advancing its transcript." },
    { action: "play_comic", caseId: caseDefinition.id, why: "Inspect each comic vignette and confirm its authored speech bubbles remain visible while advancing panel by panel until the board opens." },
    { action: "wait_for", target: "board", timeout: 30000, caseId: caseDefinition.id, why: "Confirm that the board appears after the comic." },
    { action: "assert_visible", target: "graph", caseId: caseDefinition.id, why: "Check that the central graph is available." },
    { action: "assert_visible", target: "css:.board-graph-dossier", caseId: caseDefinition.id, why: "Check that the graph dossier is persistent on the same board." },
    { action: "observe", ms: 1500, caseId: caseDefinition.id, why: "Read the HUD, graph and typewriter before investigating." },
    { action: "find_expandable_node", caseId: caseDefinition.id, why: "Explore the visible graph dossiers until the first node with a published neighbourhood is found." },
    { action: "assert_visible", target: "css:.graph-context-facts", caseId: caseDefinition.id, why: "Inspect the selected node's stable identity and provenance." },
    { action: "wait_for", target: "css:[data-edge-id]", first: true, state: "attached", timeout: 30000, caseId: caseDefinition.id, why: "Confirm the graph expansion exposes authored relationships." },
    { action: "click", target: "css:[data-edge-id]", first: true, force: true, caseId: caseDefinition.id, why: "Select a graph edge and inspect its route." },
    { action: "press", target: "css:[data-edge-id]", first: true, key: "Enter", caseId: caseDefinition.id, why: "Confirm the selected edge is keyboard-operable when graph lines overlap." },
    { action: "assert_visible", target: "css:.graph-route", caseId: caseDefinition.id, why: "Inspect the selected edge's source and target." },
    { action: "click", target: "#genie-command", caseId: caseDefinition.id, why: "Place the cursor in the board's Genie typewriter." },
    { action: "type", text: "How many records are there?", caseId: caseDefinition.id, why: "Issue a bounded Genie query from the typewriter." },
    { action: "press", key: "Enter", caseId: caseDefinition.id, why: "Send the Genie query without leaving the board." },
    { action: "wait_for", target: "css:.typewriter-line", timeout: 30000, caseId: caseDefinition.id, why: "Read Genie's response in the typewriter feed." },
    { action: "wait_for", target: "text:record_count=", first: true, timeout: 30000, caseId: caseDefinition.id, why: "Wait for the concrete Genie result rather than the command echo." },
    { action: "assert_visible", target: "text:record_count=", first: true, caseId: caseDefinition.id, why: "Confirm the typewriter prints the concrete Genie result, not only a completion status." },
    ...graphFraudSteps,
    { action: "assert_visible", target: "css:.graph-fraud-action.is-marked", caseId: caseDefinition.id, why: "Confirm the fraud mark is reflected in the graph dossier." },
    { action: "use_first_claim", caseId: caseDefinition.id, why: "Attach the first visible evidence declaration through the typewriter command." },
    { action: "assert_visible", target: "text:Evidence claim selection requested", caseId: caseDefinition.id, why: "Confirm the claim is attached to the investigation receipt." },
    { action: "click", target: { text: "File investigation", exact: true }, caseId: caseDefinition.id, why: "Open the investigation receipt without changing the graph workspace." },
    { action: "click", target: { role: "button", name: "Submit investigation" }, caseId: caseDefinition.id, why: "Submit the investigation and check the resolution." },
    { action: "wait_for", target: "resolution", timeout: 30000, caseId: caseDefinition.id, why: "Wait for the case resolution screen." },
    { action: "click", target: "resolution_ledger", caseId: caseDefinition.id, why: "Open the ledger to check that the attempt was recorded." },
    { action: "assert_visible", target: "resolution_ledger", caseId: caseDefinition.id, why: "Check that the investigation ledger remains available on the receipt." },
    { action: "reload", caseId: caseDefinition.id, why: "Verify that the resolution persists after reload." },
    { action: "wait_for", target: "resolution", timeout: 30000, caseId: caseDefinition.id, why: "Wait for the resolution to rebuild after reload." },
    { action: "click", target: "resolution_ledger", caseId: caseDefinition.id, why: "Reopen the persisted ledger after reload." },
    { action: "assert_visible", target: "resolution_ledger", caseId: caseDefinition.id, why: "Confirm the investigation ledger control persists after reload." },
    { action: "observe", ms: 1200, caseId: caseDefinition.id, why: "Leave the final result visible for human inspection." },
  ];
  return steps;
}

function scenarioFor(options) {
  if (options.scenario) return JSON.parse(readFileSync(options.scenario, "utf8"));
  const catalog = loadCaseCatalog();
  const requested = options.all ? catalog : options.cases.length ? catalog.filter((item) => options.cases.includes(item.id)) : catalog.filter((item) => item.id === options.caseId);
  if (!requested.length) throw new Error("No cases selected. Use --case, --cases or --all.");
  return {
    name: requested.length === 1 ? "case-" + requested[0].id : "cases-" + requested.length,
    caseIds: requested.map((item) => item.id),
    steps: requested.flatMap((item) => caseSteps(item)),
  };
}

class PlayerEngine {
  constructor(options, scenario) {
    this.options = options;
    this.scenario = scenario;
    this.catalog = loadCaseCatalog();
    this.selectedCaseIds = scenario.caseIds || [];
    this.steps = scenario.steps || [];
    this.index = 0;
    this.sequence = 0;
    this.status = "idle";
    this.paused = true;
    this.running = false;
    this.events = [];
    this.listeners = new Set();
    this.random = createRandom(options.seed);
    const captureCandidates = this.steps
      .map((step, index) => ({ step, index }))
      .filter(({ step }) => step.action !== "mark" && step.action !== "open")
      .filter(({ step }) => !/path|case.?selection|select.?path|select.?case/i.test(`${step.action || ""} ${step.target || ""} ${step.screen || ""} ${step.why || ""}`));
    const stableResolutionCandidate = captureCandidates.find(({ step }) => {
      const target = typeof step.target === "string" ? step.target : JSON.stringify(step.target ?? "");
      return step.action === "click" && /submit investigation/i.test(target);
    });
    for (let i = captureCandidates.length - 1; i > 0; i -= 1) {
      const j = Math.floor(this.random() * (i + 1));
      [captureCandidates[i], captureCandidates[j]] = [captureCandidates[j], captureCandidates[i]];
    }
    const randomCaptureCandidates = captureCandidates.filter(({ index }) => index !== stableResolutionCandidate?.index);
    const selectedCaptureCandidates = stableResolutionCandidate
      ? [stableResolutionCandidate, ...randomCaptureCandidates.slice(0, MAX_SCREENSHOTS - 1)]
      : randomCaptureCandidates.slice(0, MAX_SCREENSHOTS);
    this.captureStepIndexes = new Set(selectedCaptureCandidates.map(({ index }) => index));
    this.profile = PROFILES[options.profile];
    this.logDir = resolve(REPO_DIR, ".fga", "player-engine", "runs");
    mkdirSync(this.logDir, { recursive: true });
    this.logFile = join(this.logDir, new Date().toISOString().replaceAll(":", "-") + ".jsonl");
    this.mediaDir = resolve(REPO_DIR, ".fga", "player-engine", "media", new Date().toISOString().replaceAll(":", "-"));
    this.screenshotDir = join(this.mediaDir, "screenshots");
    mkdirSync(this.mediaDir, { recursive: true });
    mkdirSync(this.screenshotDir, { recursive: true });
    this.screenshotCount = 0;
    this.lastScreenshot = null;
    this.videoPath = null;
  }

  snapshot() {
    return {
      status: this.status,
      index: this.index,
      total: this.steps.length,
      profile: this.options.profile,
      speed: this.options.speed,
      seed: this.options.seed,
      scenario: this.scenario.name || "unnamed",
      baseUrl: this.options.baseUrl,
      cases: this.catalog,
      selectedCaseIds: this.selectedCaseIds,
      navigation: this.navigationSnapshot(),
      media: {
        recordVideo: Boolean(this.options.recordVideo),
        screenshots: Boolean(this.options.screenshots),
        directory: this.mediaDir,
        screenshotCount: this.screenshotCount,
        lastScreenshot: this.lastScreenshot,
        videoPath: this.videoPath,
        videoFinalized: Boolean(this.videoPath),
      },
      capturePlan: {
        seed: this.options.seed,
        maxScreenshots: MAX_SCREENSHOTS,
        selectedStepIndexes: [...this.captureStepIndexes].sort((left, right) => left - right),
      },
      events: this.events.slice(-500),
    };
  }

  navigationSnapshot() {
    const last = this.events.at(-1);
    return {
      url: this.page?.url() || "about:blank",
      action: last?.action || "idle",
      target: last?.target || "",
      phase: last?.phase || "engine",
      caseId: last?.caseId || "",
      message: last?.message || "Waiting for the next movement.",
      why: last?.why || "",
      step: Math.min(this.index + 1, this.steps.length),
      total: this.steps.length,
    };
  }

  publish(event) {
    const record = {
      sequence: ++this.sequence,
      timestamp: new Date().toISOString(),
      step: this.index + 1,
      ...event,
    };
    this.events.push(record);
    appendFileSync(this.logFile, JSON.stringify(record) + "\n", "utf8");
    const payload = JSON.stringify(this.snapshot());
    for (const listener of this.listeners) listener(payload);
  }

  subscribe(listener) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  async openBrowser() {
    const profileDir = mkdtempSync(join(tmpdir(), "fga-player-chrome-"));
    const contextOptions = {
      channel: this.options.channel,
      headless: !this.options.headed,
      viewport: { width: 1440, height: 900 },
      locale: "en-US",
    };
    if (this.options.recordVideo) {
      contextOptions.recordVideo = { dir: this.mediaDir, size: { width: 1440, height: 900 } };
    }
    this.context = await chromium.launchPersistentContext(profileDir, {
      ...contextOptions,
    });
    this.page = this.context.pages()[0] || await this.context.newPage();
  }

  async launch() {
    await this.openBrowser();
    this.publish({
      phase: "engine",
      status: "ready",
      action: "launch_chrome",
      scenario: this.scenario.name || "unnamed",
      profile: this.options.profile,
      speed: this.options.speed,
      seed: this.options.seed,
      caseIds: this.selectedCaseIds,
      target: this.options.baseUrl,
      why: "Open visible Chrome with an isolated profile so the run is reproducible.",
      message: "Chrome is ready; the engine is paused until Play or Step is pressed.",
      capturePlan: {
        seed: this.options.seed,
        maxScreenshots: MAX_SCREENSHOTS,
        selectedStepIndexes: [...this.captureStepIndexes].sort((left, right) => left - right),
      },
    });
  }

  async close() {
    if (!this.context) return;
    const video = this.page?.video();
    await this.context.close();
    if (video) this.videoPath = await video.path().catch(() => null);
    this.context = null;
    this.page = null;
  }

  async humanDelay(kind) {
    const range = kind === "hover" ? [this.profile.hover, this.profile.hover] : this.profile[kind];
    const amount = Math.round(randomBetween(this.random, range) * SPEEDS[this.options.speed]);
    await sleep(amount);
  }

  async captureScreenshot(label = "manual") {
    if (!this.page) throw new Error("Chrome is not available for screenshots.");
    const url = this.page.url();
    if (/\/paths(?:\/|$)/i.test(url)) return null;
    this.screenshotCount += 1;
    const safeLabel = String(label).replace(/[^a-z0-9_-]+/gi, "-").replace(/^-|-$/g, "") || "capture";
    const filename = String(this.screenshotCount).padStart(4, "0") + "-" + safeLabel + ".png";
    const path = join(this.screenshotDir, filename);
    await this.page.screenshot({ path, fullPage: false });
    this.lastScreenshot = relative(REPO_DIR, path);
    this.publish({
      phase: "media",
      status: this.status,
      action: "capture_screenshot",
      target: this.page.url(),
      why: label === "manual" ? "Capture the current browser state for visual inspection." : "Keep a visual checkpoint for this movement.",
      message: "Screenshot saved: " + this.lastScreenshot,
      media: { screenshot: this.lastScreenshot },
    });
    return this.lastScreenshot;
  }

  async stabilizeScreenshotForStep(step) {
    if (this.page.url().includes("/intro")) {
      const comic = this.page.locator(".comic-experience .panel-by-panel--immersive");
      await comic.waitFor({ state: "visible", timeout: 30_000 });
      const stage = comic.locator(".panel-by-panel__stage").first();
      await stage.waitFor({ state: "visible", timeout: 30_000 });
      const image = stage.locator("img").first();
      if (await image.count()) {
        await image.waitFor({ state: "visible", timeout: 30_000 });
        await image.evaluate(async (element) => {
          if (element instanceof HTMLImageElement && typeof element.decode === "function") await element.decode().catch(() => undefined);
        });
      } else {
        await stage.locator(".comic-fallback").waitFor({ state: "visible", timeout: 30_000 });
      }
      await this.page.waitForFunction(() => {
        const stage = document.querySelector(".comic-experience .panel-by-panel__stage");
        if (!(stage instanceof HTMLElement)) return false;
        const box = stage.getBoundingClientRect();
        const image = stage.querySelector("img");
        const imageReady = !(image instanceof HTMLImageElement) || (image.complete && image.naturalWidth > 0 && image.naturalHeight > 0);
        return imageReady && box.width >= window.innerWidth * 0.9 && box.height >= window.innerHeight * 0.9;
      }, null, { timeout: 30_000 });
      await this.page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    }
    if (step.action === "play_comic") {
      // The comic can finish while BoardPage is still rebuilding the
      // authoritative workspace. Do not preserve the transient loading screen
      // as visual evidence; wait for the real board contract before capture.
      await this.page.locator("main.board-shell").waitFor({ state: "visible", timeout: 30_000 });
      await this.page.locator("#board-title").waitFor({ state: "visible", timeout: 30_000 });
      await this.page.locator(".graph-canvas").waitFor({ state: "visible", timeout: 30_000 });
      await this.page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      return;
    }
    if (step.action === "press" && step.key === "Enter" && !step.target) {
      // Entering a Genie command starts an async local request. Wait for the
      // typewriter to return to READY so a checkpoint does not freeze the
      // transient PROCESSING state as visual evidence.
      const typewriter = this.page.locator(".typewriter");
      if (await typewriter.count()) {
        await this.page.locator(".typewriter-line").last().waitFor({ state: "visible", timeout: 30_000 });
        await this.page.locator(".typewriter-roll__status").filter({ hasText: "READY" }).waitFor({ state: "visible", timeout: 30_000 });
        await this.page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      }
      return;
    }
    if (this.page.url().includes("/resolution")) {
      // Resolution screenshots can be scheduled by a later wait_for step,
      // after the submit click has already completed. Wait for the closing
      // stage itself, not only the receipt heading: the first render can have
      // a zero-height stage while the comic sheet is still being laid out.
      await this.page.locator("#resolution-title").waitFor({ state: "visible", timeout: 30_000 });
      const comic = this.page.locator("[data-resolution-screen='public'] .resolution-dialogue .panel-by-panel--immersive");
      if (await comic.count()) {
        const stage = comic.locator(".panel-by-panel__stage").first();
        await stage.waitFor({ state: "visible", timeout: 30_000 });
        const image = stage.locator("img").first();
        if (await image.count()) {
          await image.waitFor({ state: "visible", timeout: 30_000 });
          await image.evaluate(async (element) => {
            if (element instanceof HTMLImageElement && typeof element.decode === "function") await element.decode().catch(() => undefined);
          });
        } else {
          await stage.locator(".comic-fallback").waitFor({ state: "visible", timeout: 30_000 });
        }
        await this.page.waitForFunction(() => {
          const stage = document.querySelector("[data-resolution-screen='public'] .resolution-dialogue .panel-by-panel__stage");
          const title = document.querySelector("#resolution-title");
          if (!(stage instanceof HTMLElement) || !(title instanceof HTMLElement)) return false;
          const stageBox = stage.getBoundingClientRect();
          const titleBox = title.getBoundingClientRect();
          const image = stage.querySelector("img");
          const fallback = stage.querySelector(".comic-fallback");
          const imageReady = !(image instanceof HTMLImageElement) || (image.complete && image.naturalWidth > 0 && image.naturalHeight > 0);
          const imageBox = image?.getBoundingClientRect();
          const imageSized = !imageBox || (imageBox.width >= stageBox.width * 0.9 && imageBox.height >= stageBox.height * 0.9);
          const fallbackReady = fallback instanceof HTMLElement && fallback.getBoundingClientRect().height >= stageBox.height * 0.9;
          return titleBox.width > 0 && titleBox.height > 0 && stageBox.width >= window.innerWidth * 0.6 && stageBox.height >= Math.max(220, window.innerHeight * 0.3) && ((imageReady && imageSized) || fallbackReady);
        }, null, { timeout: 30_000 });
      }
      await this.page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      return;
    }
    if (step.action !== "click") return;
    const target = typeof step.target === "string" ? step.target : JSON.stringify(step.target ?? "");
    if (!/submit investigation/i.test(target)) return;

    // Filing is an async route transition. A screenshot taken immediately
    // after the click records the modal backdrop instead of the immutable
    // receipt, which makes the visual checkpoint misleading. Wait for the
    // public resolution screen to own the document before capturing it.
    await this.page.locator("#resolution-title").waitFor({ state: "visible", timeout: 30_000 });
    const comicImage = this.page.locator("[data-resolution-screen='public'] .resolution-dialogue .panel-by-panel__stage img").first();
    if (await comicImage.count()) {
      await comicImage.waitFor({ state: "visible", timeout: 30_000 });
      await comicImage.evaluate(async (image) => {
        if (image instanceof HTMLImageElement && typeof image.decode === "function") await image.decode().catch(() => undefined);
      });
    }
    await this.page.waitForFunction(() => {
      const title = document.querySelector("#resolution-title");
      if (!(title instanceof HTMLElement)) return false;
      const style = window.getComputedStyle(title);
      const box = title.getBoundingClientRect();
      const image = document.querySelector("[data-resolution-screen='public'] .resolution-dialogue .panel-by-panel__stage img");
      const imageReady = !(image instanceof HTMLImageElement) || (image.complete && image.naturalWidth > 0 && image.naturalHeight > 0);
      return style.display !== "none" && style.visibility !== "hidden" && box.width > 0 && box.height > 0 && imageReady;
    }, null, { timeout: 30_000 });
    await this.page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  }

  async restartBrowserForMedia() {
    await this.close();
    await this.openBrowser();
    await this.page.goto("about:blank");
  }

  async configureMedia({ video, screenshots }) {
    if (this.running) throw new Error("Pause the engine before changing media settings.");
    const nextVideo = Boolean(video);
    const nextScreenshots = Boolean(screenshots);
    const videoChanged = nextVideo !== Boolean(this.options.recordVideo);
    if (videoChanged) {
      this.options.recordVideo = nextVideo;
      await this.restartBrowserForMedia();
      this.index = 0;
      this.status = "idle";
      this.paused = true;
      this.events = [];
      this.sequence = 0;
    }
    this.options.screenshots = nextScreenshots;
    this.publish({
      phase: "engine",
      status: this.status,
      action: "configure_media",
      why: "Choose whether this run should keep a video or visual checkpoints.",
      message: videoChanged ? "Media settings applied; the scenario was reset." : "Media settings applied.",
    });
  }

  async moveTo(locator) {
    await locator.scrollIntoViewIfNeeded();
    const box = await locator.boundingBox();
    if (!box) throw new Error("Target has no visible bounding box");
    await this.page.mouse.move(box.x + box.width / 2, box.y + box.height / 2, { steps: 12 });
  }

  async executeAction(step) {
    const action = step.action;
    const caseDefinition = this.catalog.find((item) => item.id === step.caseId) || {};
    if (action === "mark") return;
    if (action === "open") {
      const url = new URL(step.url || "/", this.options.baseUrl).toString();
      await this.page.goto(url, { waitUntil: "domcontentloaded" });
      return;
    }
    if (action === "observe" || action === "wait") {
      await sleep(Math.max(100, Number(step.ms || 1000)));
      return;
    }
    if (action === "move") {
      await this.moveTo(targetLocator(this.page, step.target));
      return;
    }
    if (action === "hover") {
      const locator = targetLocator(this.page, step.target);
      await this.moveTo(locator);
      await locator.hover();
      await this.humanDelay("hover");
      return;
    }
    if (action === "click") {
      const locator = targetLocator(this.page, step.target);
      const activeLocator = locator.first();
      await this.moveTo(activeLocator);
      await this.humanDelay("before");
      await activeLocator.click({ delay: Math.round(80 * SPEEDS[this.options.speed]), force: Boolean(step.force) });
      return;
    }
    if (action === "click_if_present") {
      const locator = targetLocator(this.page, step.target);
      if (!(await locator.count()) || !(await locator.first().isEnabled())) return "skipped";
      await this.moveTo(locator.first());
      await this.humanDelay("before");
      await locator.first().click({ delay: Math.round(80 * SPEEDS[this.options.speed]) });
      return;
    }
    if (action === "press") {
      if (step.target) {
        const locator = targetLocator(this.page, step.target);
        await (step.first ? locator.first() : locator).focus();
      }
      await this.page.keyboard.press(step.key);
      return;
    }
    if (action === "type") {
      const text = String(step.text || "");
      if (step.target) await targetLocator(this.page, step.target).focus();
      await this.page.keyboard.type(text, { delay: Math.round(this.profile.type * SPEEDS[this.options.speed]) });
      return;
    }
    if (action === "check") {
      await targetLocator(this.page, step.target).first().check();
      return;
    }
    if (action === "reload") {
      await this.page.reload({ waitUntil: "domcontentloaded" });
      return;
    }
    if (action === "play_comic") {
      let checkedBubbleCount = 0;
      let lastComicIndex = -1;
      const visitedComicPages = new Set();
      let expectedComicPageCount = null;
      for (let attempt = 0; attempt < 80; attempt += 1) {
        const state = await this.page.evaluate(() => {
          if (document.querySelector("main.board-shell")) return { state: "board", bubbleCount: 0 };
          const stage = document.querySelector(".panel-by-panel__stage");
          if (!stage) return { state: "done", bubbleCount: 0 };
          const comic = document.querySelector(".panel-by-panel--immersive");
          const comicIndex = Number(comic?.getAttribute("data-comic-index"));
          const comicPageId = comic?.getAttribute("data-comic-page-id") ?? "";
          const comicPageCount = Number(comic?.getAttribute("data-comic-page-count"));
          if (!Number.isInteger(comicIndex) || comicIndex < 0 || !comicPageId || !Number.isInteger(comicPageCount) || comicPageCount < 1) {
            return { state: "invalid-progress", bubbleCount: 0, comicIndex, comicPageId, comicPageCount };
          }
          const bubbleCount = [...document.querySelectorAll(".panel-by-panel__bubble")].filter((bubble) => {
            const rect = bubble.getBoundingClientRect();
            const style = window.getComputedStyle(bubble);
            return rect.width > 0 && rect.height > 0 && style.display !== "none" && style.visibility !== "hidden";
          }).length;
          const embeddedDialogue = stage.getAttribute("data-comic-embedded-dialogue") === "true";
          if (!bubbleCount && !embeddedDialogue) return { state: "missing-bubbles", bubbleCount: 0, embeddedDialogue: false };
          stage.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true, view: window }));
          return { state: "clicked", bubbleCount: bubbleCount || (embeddedDialogue ? 1 : 0), embeddedDialogue, comicIndex, comicPageId, comicPageCount };
        });
        if (state.state === "invalid-progress") throw new Error(`Comic progress metadata is invalid: ${JSON.stringify(state)}`);
        if (state.state === "missing-bubbles") throw new Error("Comic vignette has no visible authored speech bubble.");
        if (state.state === "clicked") {
          if (state.comicIndex !== lastComicIndex + 1) throw new Error(`Comic vignette sequence jumped from ${lastComicIndex} to ${state.comicIndex}.`);
          if (visitedComicPages.has(state.comicPageId)) throw new Error(`Comic vignette repeated page ${state.comicPageId}.`);
          if (expectedComicPageCount === null) expectedComicPageCount = state.comicPageCount;
          if (state.comicPageCount !== expectedComicPageCount) throw new Error("Comic page count changed while playing.");
          visitedComicPages.add(state.comicPageId);
          lastComicIndex = state.comicIndex;
        }
        checkedBubbleCount += state.bubbleCount;
        if (state.state !== "clicked") {
          if (state.state === "board" && checkedBubbleCount === 0) throw new Error("Opening comic reached the board without exposing a visible authored speech bubble.");
          break;
        }
        await this.page.waitForFunction((previousIndex) => {
          if (document.querySelector("main.board-shell")) return true;
          const comic = document.querySelector(".panel-by-panel--immersive");
          return Number(comic?.getAttribute("data-comic-index")) !== previousIndex;
        }, state.comicIndex, { timeout: 15_000 });
      }
      if (visitedComicPages.size === 0) throw new Error("Opening comic did not expose a playable vignette.");
      if (expectedComicPageCount !== null && visitedComicPages.size !== expectedComicPageCount) {
        throw new Error(`Opening comic stopped after ${visitedComicPages.size} of ${expectedComicPageCount} vignettes.`);
      }
      return;
    }
    if (action === "use_first_claim") {
      const fileInvestigation = this.page.getByRole("button", { name: "File investigation" });
      if (await fileInvestigation.count()) await fileInvestigation.click();
      const claim = this.page.locator(".submission-reference code").first();
      await claim.waitFor({ state: "visible", timeout: 15000 });
      const claimId = (await claim.textContent())?.trim();
      if (!claimId) throw new Error("The case exposes no player-facing evidence claim.");
      const closeInvestigation = this.page.locator(".board-investigator-modal__close").first();
      if (await closeInvestigation.count()) await closeInvestigation.click();
      const input = this.page.locator("#genie-command");
      await input.click();
      await input.type(`USE CLAIM ${claimId}`, { delay: Math.round(this.profile.type * SPEEDS[this.options.speed]) });
      await input.press("Enter");
      return;
    }
    if (action === "find_expandable_node") {
      if (caseDefinition.graphNodeId) {
        const selected = await this.page.evaluate((nodeId) => {
          const node = document.querySelector(`[data-node-id="${nodeId}"]`);
          if (!node) return false;
          node.focus();
          node.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true }));
          return true;
        }, caseDefinition.graphNodeId);
        if (!selected) throw new Error(`Preferred graph node is not visible: ${caseDefinition.graphNodeId}`);
        await this.page.waitForSelector(".graph-expand-action", { state: "visible", timeout: 5000 });
        await this.page.locator(".graph-expand-action").first().evaluate((node) => node.click());
        await this.page.waitForSelector("[data-edge-id]", { state: "attached", timeout: 15000 });
        return;
      }
      const nodes = this.page.locator("[data-node-id]");
      const count = await nodes.count();
      const candidates = [...new Set([
        ...Array.from({ length: Math.min(12, count) }, (_, index) => index),
        ...Array.from({ length: Math.ceil(Math.min(300, count) / 10) }, (_, index) => index * 10),
        Math.floor(count * .25), Math.floor(count * .5), Math.floor(count * .75), count - 1,
      ])].filter((index) => index === -1 || (index >= 0 && index < count));
      for (const index of candidates) {
        const node = nodes.nth(index);
        try {
          await node.press("Enter", { timeout: 1200 });
        } catch {
          continue;
        }
        const expand = this.page.locator(".graph-expand-action").first();
        if (!(await expand.count())) continue;
        try {
          await expand.click({ force: true, timeout: 1500 });
        } catch {
          continue;
        }
        for (let attempt = 0; attempt < 20; attempt += 1) {
          if (await this.page.locator("[data-edge-id]").count()) return;
          await this.page.waitForTimeout(250);
        }
      }
      throw new Error("No visible graph node exposed a published neighbourhood.");
    }
    if (action === "wait_for") {
      const locator = targetLocator(this.page, step.target);
      const activeLocator = locator.first();
      await activeLocator.waitFor({
        state: step.state || "visible",
        timeout: Number(step.timeout || 15000),
      });
      return;
    }
    if (action === "wait_if_present") {
      const locator = targetLocator(this.page, step.target);
      if (!(await locator.count())) return "skipped";
      await locator.first().waitFor({ state: step.state || "visible", timeout: Number(step.timeout || 15000) });
      return;
    }
    if (action === "assert_visible") {
      const locator = targetLocator(this.page, step.target);
      // Text assertions can intentionally match both the visible transcript
      // and its aria-live mirror.  Check one concrete match so Playwright's
      // strict locator mode does not turn a valid duplicated accessibility
      // representation into a false engine failure.
      const activeLocator = locator.first();
      if (!(await activeLocator.isVisible())) throw new Error("Expected target to be visible: " + step.target);
      return;
    }
    throw new Error("Unsupported player action: " + action);
  }

  async runStep(step, source = "scenario") {
    const reason = step.why || "Execute the movement defined by the scenario.";
    this.publish({
      phase: "step",
      status: "running",
      source,
      caseId: step.caseId || this.scenario.caseId || "",
      action: step.action,
      target: step.target || step.url || "",
      why: reason,
      message: "Running movement.",
    });
    try {
      await this.humanDelay("before");
      const outcome = await this.executeAction(step);
      await this.humanDelay("after");
      const shouldCapture = this.options.screenshots && this.screenshotCount < MAX_SCREENSHOTS && this.captureStepIndexes.has(this.index);
      if (shouldCapture) await this.stabilizeScreenshotForStep(step);
      const screenshot = shouldCapture
        ? await this.captureScreenshot("step-" + String(this.index + 1).padStart(3, "0"))
        : null;
      this.publish({
        phase: "step",
        status: "passed",
        source,
        caseId: step.caseId || this.scenario.caseId || "",
        action: step.action,
        target: step.target || step.url || "",
        why: reason,
        message: outcome === "skipped" ? "Optional movement skipped: the control is not available in this case." : "Movement completed.",
        media: screenshot ? { screenshot } : undefined,
      });
      if (source === "scenario") this.index += 1;
    } catch (error) {
      this.status = "failed";
      this.paused = true;
      this.running = false;
      this.publish({
        phase: "step",
        status: "failed",
        source,
        caseId: step.caseId || this.scenario.caseId || "",
        action: step.action,
        target: step.target || step.url || "",
        why: reason,
        message: error instanceof Error ? error.message : String(error),
      });
      throw error;
    }
  }

  async pump() {
    if (this.running) return;
    this.running = true;
    while (!this.paused && this.index < this.steps.length) {
      await this.runStep(this.steps[this.index]);
      if (this.paused) break;
    }
    this.running = false;
    if (!this.paused && this.index >= this.steps.length) {
      this.status = "completed";
      this.publish({
        phase: "engine",
        status: "completed",
        action: "scenario_complete",
        why: "Check that the complete scenario finishes without failures.",
        message: "Scenario completed.",
      });
      this.options.onComplete?.();
    } else if (this.status !== "failed") {
      this.status = "paused";
      this.publish({
        phase: "engine",
        status: "paused",
        action: "scenario_paused",
        why: "Return control to the player or panel operator.",
        message: "Engine paused.",
      });
    }
  }

  play() {
    if (this.status === "completed") return;
    this.status = "running";
    this.paused = false;
    this.publish({
      phase: "engine",
      status: "running",
      action: "play",
      why: "Continue the run with human profile and timing.",
      message: "Playback started.",
    });
    void this.pump().catch((error) => {
      this.options.onFailure?.(error);
    });
  }

  pause() {
    this.paused = true;
    if (this.status !== "failed" && this.status !== "completed") this.status = "paused";
    this.publish({
      phase: "engine",
      status: this.status,
      action: "pause",
      why: "Allow the player to inspect the movement list before continuing.",
      message: "Playback paused.",
    });
  }

  async stepOnce() {
    if (this.running || this.index >= this.steps.length) return;
    this.paused = true;
    this.status = "paused";
    await this.runStep(this.steps[this.index]);
    if (this.index >= this.steps.length) {
      this.status = "completed";
      this.publish({
        phase: "engine",
        status: "completed",
        action: "scenario_complete",
        why: "Check that the scenario finishes when the last movement runs.",
        message: "Scenario completed.",
      });
    }
  }

  async consoleCommand(command) {
    await this.runStep(command, "console");
  }

  async selectCases(caseIds) {
    if (this.running) throw new Error("Pause the engine before changing the case selection.");
    const definitions = this.catalog.filter((item) => caseIds.includes(item.id));
    if (!definitions.length) throw new Error("Select at least one case.");
    this.scenario = {
      name: definitions.length === 1 ? "case-" + definitions[0].id : "cases-" + definitions.length,
      caseIds: definitions.map((item) => item.id),
      steps: definitions.flatMap((item) => caseSteps(item)),
    };
    this.steps = this.scenario.steps;
    this.selectedCaseIds = this.scenario.caseIds;
    this.index = 0;
    this.sequence = 0;
    this.events = [];
    this.status = "idle";
    this.paused = true;
    await this.page.goto("about:blank");
    this.publish({
      phase: "engine",
      status: "idle",
      action: "select_cases",
      caseId: this.selectedCaseIds.join(","),
      why: "Choose one, several or all cases from the visual panel.",
      message: "Selection applied: " + this.selectedCaseIds.join(", "),
    });
  }

  configure({ profile, speed }) {
    if (profile && !PROFILES[profile]) throw new Error("Unknown profile: " + profile);
    if (speed && !SPEEDS[speed]) throw new Error("Unknown speed: " + speed);
    if (profile) {
      this.options.profile = profile;
      this.profile = PROFILES[profile];
    }
    if (speed) this.options.speed = speed;
    this.publish({
      phase: "engine",
      status: this.status,
      action: "configure_player",
      why: "Change the player profile and speed without leaving the visual panel.",
      message: "Profile " + this.options.profile + " · speed " + this.options.speed,
    });
  }

  async reset() {
    this.pause();
    this.index = 0;
    this.status = "idle";
    this.events = [];
    this.sequence = 0;
    await this.page.goto("about:blank");
    this.publish({
      phase: "engine",
      status: "idle",
      action: "reset",
      why: "Restart the scenario from a clean page.",
      message: "Scenario reset. Backend mutations are not undone.",
    });
  }
}

function sendJson(response, status, payload) {
  response.writeHead(status, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" });
  response.end(JSON.stringify(payload));
}

function panelHtml() {
  return [
    "<!doctype html>",
    "<html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
    "<title>FGA Player Engine</title>",
    "<style>",
    ":root{color-scheme:dark;font-family:Inter,Segoe UI,sans-serif;background:#111;color:#ead8b0}",
    "*{box-sizing:border-box}html,body{height:100%;overflow:hidden}body{margin:0;background:radial-gradient(circle at 20% 0,#3b2918,#111 45%);color:#ead8b0}",
    "header{height:62px;padding:10px 18px;border-bottom:1px solid #6f5128;background:#17100a;display:flex;justify-content:space-between;gap:14px;align-items:center}",
    "h1{font-size:18px;margin:0;color:#f0c56c}small{color:#aa8d61}.header-actions{display:flex;align-items:center;gap:8px}.layout{display:grid;grid-template-columns:minmax(290px,360px) minmax(0,1fr);gap:10px;padding:10px;height:calc(100vh - 104px);min-height:0}.control-rail,.game-panel{border:1px solid #5e4425;background:#18120c;box-shadow:0 12px 30px #0008;min-height:0;display:flex;flex-direction:column;overflow:hidden}.control-rail{transition:visibility .18s ease,opacity .18s ease}.rail-header{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;padding:9px 11px;border-bottom:1px solid #4f3922;flex:0 0 auto}.rail-header h2,.game-panel__header h2{font-size:12px;text-transform:uppercase;letter-spacing:.08em;color:#d9a94f;padding:0;margin:0;border:0}.rail-subtitle{margin:4px 0 0;font-size:10px;color:#9e896b}.rail-scroll{display:flex;flex-direction:column;min-height:0;overflow:auto}.rail-section{flex:0 0 auto;border:0;border-bottom:1px solid #4f3922;box-shadow:none;min-height:0;display:flex;flex-direction:column;overflow:hidden}.rail-section>h2{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#d9a94f;padding:8px 11px;margin:0;border-bottom:1px solid #3d2c1b;flex:0 0 auto}.rail-section--timeline{flex:1 1 280px;min-height:180px}.game-panel__header{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 11px;border-bottom:1px solid #4f3922;flex:0 0 auto}.rail-toggle{border:1px solid #a87b38;background:#2c1d0f;color:#f2d89b;padding:6px 8px;cursor:pointer;white-space:nowrap}.rail-toggle:hover{background:#543617}.rail-toggle--open{display:none}",
    ".preview{padding:10px;background:#0b0907;display:flex;flex-direction:column;gap:6px;min-height:0;flex:1}.preview-frame{min-height:0;flex:1;display:grid;place-items:center;overflow:hidden;border:1px solid #604521;background:#15100b}.preview-frame img{display:block;width:100%;height:100%;object-fit:contain;image-rendering:auto}.preview-note{margin:0;color:#9e896b;font-size:10px;flex:0 0 auto}",
    ".navigation{height:42px;padding:6px 14px;border-bottom:1px solid #4f3922;background:#100c08;display:grid;grid-template-columns:auto minmax(130px,1fr) minmax(160px,1.3fr) minmax(170px,1.8fr) minmax(70px,.4fr);gap:10px;align-items:center;font-size:11px}.navigation strong{color:#f0c56c;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.navigation span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.nav-label{color:#9e896b;text-transform:uppercase;letter-spacing:.08em}.nav-url{color:#8ebbd2;font-family:ui-monospace,monospace}.nav-progress{height:3px;background:#332414;overflow:hidden}.nav-progress span{display:block;height:100%;background:#c99035;transition:width .2s ease}",
    ".controls{display:flex;flex-wrap:wrap;gap:6px;padding:9px}.controls button,.command button,.media button{border:1px solid #a87b38;background:#2c1d0f;color:#f2d89b;padding:7px 9px;cursor:pointer}.controls button:hover,.command button:hover,.media button:hover{background:#543617}.controls button:disabled,.media button:disabled{opacity:.45;cursor:not-allowed}",
    ".meta{padding:9px 11px;border-bottom:1px solid #4f3922;display:grid;gap:4px;font-size:11px;flex:0 0 auto}.pill{display:inline-block;padding:3px 7px;border-radius:20px;background:#5d4323;color:#f5d992}.status-running{color:#71d09a}.status-failed{color:#ff8b7b}.status-completed{color:#8ed6ff}",
    ".picker{flex:0 0 145px;overflow:auto;padding:5px}.picker label{display:flex;gap:7px;align-items:center;padding:5px 7px;border-bottom:1px solid #332414;font-size:11px;color:#d9c394}.picker label:hover{background:#2b1b0e}.picker small{display:block;color:#917955}.timeline{flex:1;min-height:0;overflow:auto;padding:5px}.event{border-left:3px solid #66502d;padding:6px 8px;margin:5px 0;background:#21170d;font-size:11px}.event.running{border-color:#e3b658}.event.passed{border-color:#5ac48a}.event.failed{border-color:#e06a5d}.event .top{display:flex;justify-content:space-between;gap:6px;color:#f1d38f}.event p{margin:4px 0;color:#c5ad84}.event .why{color:#8f795c}.event .target{color:#83b8cd;font-family:ui-monospace,monospace;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",
    ".console{padding:9px 11px;flex:0 0 auto}.console label{display:flex;justify-content:space-between;gap:8px;align-items:center;font-size:11px;margin-bottom:7px}.console select{background:#0b0a08;color:#ead8b0;border:1px solid #604521;padding:5px}.console textarea{width:100%;height:76px;background:#0b0a08;color:#d6c39b;border:1px solid #604521;padding:8px;font:11px ui-monospace,monospace;resize:none}.console p{font-size:10px;color:#9e896b;margin:5px 0}.state{padding:9px 11px;font:11px ui-monospace,monospace;color:#cbb587;white-space:pre-wrap;overflow:auto;min-height:0;flex:0 1 180px}.media{padding:9px 11px;border-bottom:1px solid #4f3922;flex:0 0 auto}.media-row{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11px;margin:5px 0}.media input{accent-color:#c99035}.media-path{color:#8ebbd2;font:10px ui-monospace,monospace;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:6px}.layout.rail-collapsed{grid-template-columns:0 minmax(0,1fr);gap:0;padding-left:0}.layout.rail-collapsed .control-rail{visibility:hidden;opacity:0;min-width:0;border:0;box-shadow:none}.layout.rail-collapsed .rail-toggle--open{display:inline-flex}",
    "@media(max-width:1100px){.layout{grid-template-columns:minmax(260px,320px) minmax(0,1fr);gap:7px;padding:7px}.navigation{grid-template-columns:auto minmax(120px,1fr) minmax(140px,1fr) minmax(130px,1fr) 70px}.header-actions{gap:4px}}@media(max-width:860px){html,body{overflow:auto}.layout{height:auto;min-height:calc(100vh - 104px);display:block;position:relative;padding:7px}.control-rail{position:absolute;z-index:5;inset:7px auto 7px 7px;width:min(360px,calc(100vw - 14px));height:calc(100% - 14px);transition:transform .2s ease,visibility .2s ease;box-shadow:16px 0 34px #000b}.layout.rail-collapsed{display:block;padding:7px}.layout.rail-collapsed .control-rail{visibility:visible;opacity:1;transform:translateX(calc(-100% - 14px));border:1px solid #5e4425;box-shadow:16px 0 34px #000b}.game-panel{min-height:calc(100vh - 118px)}.navigation{grid-template-columns:auto 1fr 90px}.nav-url{display:none}}@media(max-width:620px){header{padding:10px}.layout{min-height:calc(100vh - 116px)}.navigation{height:auto;min-height:42px;grid-template-columns:auto 1fr}.nav-progress{display:none}.game-panel{min-height:calc(100vh - 130px)}}",
    "</style></head><body>",
    "<header><div><h1>FGA Player Engine</h1><small>Full-screen test center · visible Chrome · human-paced</small></div><div class='header-actions'><button data-control='fullscreen'>Fullscreen</button><div id='status' class='pill'>idle</div></div></header>",
    "<nav class='navigation' aria-live='polite'><span class='nav-label'>Navigation</span><strong id='nav-action'>idle</strong><span id='nav-target'>Waiting for the next movement.</span><span class='nav-url' id='nav-url'>about:blank</span><div class='nav-progress' aria-label='Scenario progress'><span id='nav-progress-bar' style='width:0%'></span></div></nav>",
    "<main id='layout' class='layout'>",
    "<aside class='control-rail' id='control-rail' aria-label='Test Center controls'><div class='rail-header'><div><h2>Test Center</h2><p class='rail-subtitle'>Controls, evidence and run state</p></div><button class='rail-toggle' data-control='toggle-rail' aria-expanded='true' aria-controls='control-rail'>Collapse</button></div><div class='rail-scroll'><section class='rail-section'><h2>Controls</h2><div class='controls'><button data-control='play'>Play</button><button data-control='pause'>Pause</button><button data-control='step'>Step</button><button data-control='reset'>Reset</button></div><div class='meta' id='meta'></div></section><section class='rail-section'><h2>Cases</h2><div class='controls'><button data-control='select-all'>All</button><button data-control='clear'>Clear</button><button data-control='apply'>Apply selection</button></div><div class='picker' id='picker'></div></section><section class='rail-section rail-section--timeline'><h2>Movements</h2><div class='timeline' id='timeline'></div></section><section class='rail-section'><h2>Player profile</h2><div class='console'><label>Profile <select id='profile'><option value='novice_slow'>Slow novice</option><option value='novice_normal'>Normal novice</option><option value='novice_impulsive'>Impulsive novice</option><option value='methodical'>Methodical</option></select></label><label>Speed <select id='speed'><option value='slow'>Slow</option><option value='normal'>Normal</option><option value='fast'>Fast</option></select></label></div></section><section class='rail-section'><h2>Optional console</h2><div class='console'><p>Manual commands are optional and do not advance the scenario.</p><textarea id='command'>{\"action\":\"observe\",\"ms\":1200,\"why\":\"Observe the screen as a new player\"}</textarea><button data-control='command'>Run command</button></div></section><section class='rail-section'><h2>Media capture</h2><div class='media'><label class='media-row'><span>Record video</span><input id='record-video' type='checkbox'></label><label class='media-row'><span>Screenshot after each movement</span><input id='capture-screenshots' type='checkbox'></label><button data-control='capture'>Take screenshot now</button><div class='media-path' id='media-path'>Media folder will appear here.</div></div></section><section class='rail-section'><h2>State</h2><div class='state' id='state'></div></section><section class='rail-section'><h2>Run summary</h2><div class='state' id='summary'></div></section><section class='rail-section'><h2>Usage</h2><div class='console'><p>Play runs the scenario. Step executes one movement. Pause leaves Chrome visible for manual inspection. Reset returns to about:blank; backend mutations are not undone.</p><p>The JSONL log is stored in .fga/player-engine/runs.</p><p>Video is finalized when the Chrome session closes. Screenshots are saved immediately.</p></div></section></div></aside>",
    "<section class='game-panel'><div class='game-panel__header'><h2>Live game under test</h2><button class='rail-toggle rail-toggle--open' data-control='toggle-rail' aria-expanded='false' aria-controls='control-rail'>Show test panel</button></div><div class='preview'><div class='preview-frame'><img id='game-preview' alt='Live preview of the game under test' src='/preview.png'></div><p class='preview-note'>This is the same browser page controlled by the engine.</p></div></section>",
    "</main>",
    "<script>",
    "let current;",
    "const status = document.querySelector('#status');",
    "const meta = document.querySelector('#meta');",
    "const timeline = document.querySelector('#timeline');",
    "const picker = document.querySelector('#picker');",
    "const stateBox = document.querySelector('#state');",
    "const summary = document.querySelector('#summary');",
    "const navAction = document.querySelector('#nav-action');",
    "const navTarget = document.querySelector('#nav-target');",
    "const navUrl = document.querySelector('#nav-url');",
    "const navProgress = document.querySelector('#nav-progress-bar');",
    "const mediaPath = document.querySelector('#media-path');",
    "const recordVideo = document.querySelector('#record-video');",
    "const captureScreenshots = document.querySelector('#capture-screenshots');",
    "const layout = document.querySelector('#layout');",
    "const railToggleButtons = document.querySelectorAll('[data-control=toggle-rail]');",
    "function setRailCollapsed(collapsed){layout.classList.toggle('rail-collapsed',collapsed);layout.dataset.railCollapsed=String(collapsed);railToggleButtons.forEach(function(button){button.setAttribute('aria-expanded',String(!collapsed));button.textContent=collapsed?'Show test panel':'Collapse'});try{window.localStorage.setItem('fga.test-center.rail-collapsed',String(collapsed))}catch(error){void error}}",
    "function render(value){current=value;status.textContent=value.status;status.className='pill status-'+value.status;meta.textContent=value.scenario+' · '+value.index+'/'+value.total;const navigation=value.navigation||{};navAction.textContent=(navigation.action||'idle')+' · '+(navigation.step||0)+'/'+(navigation.total||value.total||0);navTarget.textContent=navigation.message||navigation.target||'Waiting for the next movement.';navUrl.textContent=navigation.url||'about:blank';navProgress.style.width=((navigation.total?Math.min(100,(navigation.step/navigation.total)*100):0))+'%';recordVideo.checked=Boolean(value.media&&value.media.recordVideo);captureScreenshots.checked=Boolean(value.media&&value.media.screenshots);mediaPath.textContent=value.media&&value.media.lastScreenshot ? 'Last capture: '+value.media.lastScreenshot : 'Media folder: '+((value.media&&value.media.directory)||'not initialized');document.querySelector('#game-preview').src='/preview.png?sequence='+(value.events.length||0);picker.innerHTML='';(value.cases||[]).forEach(function(item){const label=document.createElement('label');const input=document.createElement('input');input.type='checkbox';input.value=item.id;input.checked=(value.selectedCaseIds||[]).includes(item.id);const copy=document.createElement('span');copy.textContent=item.id+' · '+item.pathName;label.append(input,copy);picker.append(label)});timeline.innerHTML='';value.events.slice().reverse().forEach(function(event){const row=document.createElement('article');row.className='event '+event.status;const top=document.createElement('div');top.className='top';top.textContent='#'+event.sequence+' · '+(event.caseId||'engine')+' · '+(event.action||'event')+' · '+event.status;const msg=document.createElement('p');msg.textContent=event.message||'';const target=document.createElement('p');target.className='target';target.textContent=event.target||'';const why=document.createElement('p');why.className='why';why.textContent='Why: '+(event.why||'');row.append(top,msg,target,why);timeline.append(row)});stateBox.textContent=JSON.stringify({baseUrl:value.baseUrl,profile:value.profile,speed:value.speed,seed:value.seed,index:value.index,total:value.total,selectedCaseIds:value.selectedCaseIds,media:value.media},null,2);summary.textContent='Last event: '+(value.events[0] ? value.events[value.events.length-1].message : 'none')+'\\n\\nLog: .fga/player-engine/runs';}",
    "async function post(path,body){await fetch(path,{method:'POST',headers:{'content-type':'application/json'},body:body?JSON.stringify(body):'{}'})}",
    "document.querySelectorAll('[data-control]').forEach(function(button){button.addEventListener('click',async function(){const control=button.dataset.control;if(control==='toggle-rail'){setRailCollapsed(!layout.classList.contains('rail-collapsed'));return}if(control==='command'){let command;try{command=JSON.parse(document.querySelector('#command').value)}catch(error){alert(error.message);return}await post('/control/command',command)}else if(control==='select-all'){document.querySelectorAll('#picker input').forEach(function(input){input.checked=true})}else if(control==='clear'){document.querySelectorAll('#picker input').forEach(function(input){input.checked=false})}else if(control==='apply'){await post('/control/select',{caseIds:Array.from(document.querySelectorAll('#picker input:checked')).map(function(input){return input.value})})}else if(control==='fullscreen'){if(document.fullscreenElement){await document.exitFullscreen()}else{await document.documentElement.requestFullscreen().catch(function(){})}}else if(control==='capture'){await post('/control/capture')}else await post('/control/'+control)})});",
    "try{setRailCollapsed(window.localStorage.getItem('fga.test-center.rail-collapsed')==='true')}catch(error){setRailCollapsed(false)}",
    "document.querySelector('#profile').addEventListener('change',function(event){post('/control/config',{profile:event.target.value})});document.querySelector('#speed').addEventListener('change',function(event){post('/control/config',{speed:event.target.value})});",
    "document.querySelector('#record-video').addEventListener('change',function(event){post('/control/media',{video:event.target.checked,screenshots:document.querySelector('#capture-screenshots').checked})});document.querySelector('#capture-screenshots').addEventListener('change',function(event){post('/control/media',{video:document.querySelector('#record-video').checked,screenshots:event.target.checked})});document.addEventListener('fullscreenchange',function(){document.querySelector('[data-control=fullscreen]').textContent=document.fullscreenElement?'Exit fullscreen':'Fullscreen'});",
    "fetch('/api/state').then(function(response){return response.json()}).then(render);",
    "const events=new EventSource('/events');events.onmessage=function(event){render(JSON.parse(event.data))};",
    "</script></body></html>"
  ].join("\n");
}

function openPanel(url) {
  if (process.platform === "win32") {
    execFile("cmd.exe", ["/c", "start", "", url], { windowsHide: true });
  } else if (process.platform === "darwin") {
    execFile("open", [url]);
  } else {
    execFile("xdg-open", [url]);
  }
}

async function main() {
  if (process.argv.slice(2).includes("--help")) {
    printHelp();
    return;
  }
  const options = parseArgs(process.argv.slice(2));
  const scenario = scenarioFor(options);
  const engine = new PlayerEngine(options, scenario);
  await engine.launch();

  const clients = new Set();
  const server = createServer(async (request, response) => {
    const url = new URL(request.url, "http://127.0.0.1");
    if (request.method === "GET" && url.pathname === "/") {
      response.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      response.end(panelHtml());
      return;
    }
    if (request.method === "GET" && url.pathname === "/api/state") {
      sendJson(response, 200, engine.snapshot());
      return;
    }
    if (request.method === "GET" && url.pathname === "/preview.png") {
      try {
        const image = await engine.page.screenshot({ type: "png" });
        response.writeHead(200, { "Content-Type": "image/png", "Cache-Control": "no-store" });
        response.end(image);
      } catch (error) {
        sendJson(response, 503, { error: error instanceof Error ? error.message : String(error) });
      }
      return;
    }
    if (request.method === "GET" && url.pathname === "/events") {
      response.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-cache", Connection: "keep-alive" });
      response.write("data: " + JSON.stringify(engine.snapshot()) + "\n\n");
      clients.add(response);
      const unsubscribe = engine.subscribe((payload) => response.write("data: " + payload + "\n\n"));
      request.on("close", () => { unsubscribe(); clients.delete(response); });
      return;
    }
    if (request.method === "POST" && url.pathname.startsWith("/control/")) {
      let body = "";
      request.on("data", (chunk) => { body += chunk; });
      request.on("end", async () => {
        try {
          const payload = body ? JSON.parse(body) : {};
          const command = url.pathname.slice("/control/".length);
          if (command === "play") engine.play();
          else if (command === "pause") engine.pause();
          else if (command === "step") await engine.stepOnce();
          else if (command === "reset") await engine.reset();
          else if (command === "command") await engine.consoleCommand(payload);
          else if (command === "select") await engine.selectCases(payload.caseIds || []);
          else if (command === "config") engine.configure(payload);
          else if (command === "media") await engine.configureMedia(payload);
          else if (command === "capture") await engine.captureScreenshot();
          else return sendJson(response, 404, { error: "Unknown control" });
          sendJson(response, 200, engine.snapshot());
        } catch (error) {
          sendJson(response, 500, { error: error instanceof Error ? error.message : String(error) });
        }
      });
      return;
    }
    sendJson(response, 404, { error: "Not found" });
  });

  server.listen(options.port, "127.0.0.1", () => {
    const panelUrl = "http://127.0.0.1:" + options.port;
    console.log("FGA Player Engine panel: " + panelUrl);
    console.log("Scenario: " + (scenario.name || "unnamed") + " · profile: " + options.profile + " · speed: " + options.speed);
    if (options.openPanel) openPanel(panelUrl);
  });

  const shutdown = async (exitCode = 0) => {
    if (shutdown.running) return;
    shutdown.running = true;
    server.close();
    for (const client of clients) client.end();
    await engine.close();
    process.exit(exitCode);
  };
  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);
  options.onComplete = options.exitOnComplete ? shutdown : null;
  options.onFailure = options.exitOnComplete ? () => shutdown(1) : null;
  if (options.autoplay) engine.play();
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

