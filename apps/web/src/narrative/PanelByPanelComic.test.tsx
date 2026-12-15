import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { COMIC_ART_SHEET_IDS, PanelByPanelComic, comicSheetManifestForTest } from "./PanelByPanelComic";
import type { ComicPage, ComicSequence } from "../api/contracts";

function page(id: string, imageUrl: string, timelineImageUrl?: string): ComicPage {
  return {
    id,
    position: 0,
    title: id,
    narration: `Narration for ${id}`,
    image_url: imageUrl,
    alt_text: `Alt for ${id}`,
    caption: `Caption for ${id}`,
    transcript: `Transcript for ${id}`,
    audio_asset_id: null,
    timeline: {
      id: `${id}-timeline`,
      position: 0,
      image_url: timelineImageUrl ?? imageUrl,
      duration_ms: 4000,
      transition: "fade",
      effect: "still",
      caption: `Timeline caption for ${id}`,
      embedded_dialogue: true,
      bubbles: [
        {
          id: `${id}-detective`, speaker: "DETECTIVE", text: "A bounded question.", appear_ms: 0, visible_ms: 4000,
          position: { x: 10, y: 10, w: 40, h: 20 }, origin: { x: 50, y: 100 }, style: "speech",
          typewriter: { chars_per_second: 30, cursor: true }, voice: { enabled: false, language: "en-US", rate: 1, pitch: 1 },
        },
        {
          id: `${id}-partner`, speaker: "PARTNER", text: "Then read the links.", appear_ms: 0, visible_ms: 4000,
          position: { x: 50, y: 10, w: 40, h: 20 }, origin: { x: 50, y: 100 }, style: "speech",
          typewriter: { chars_per_second: 30, cursor: true }, voice: { enabled: false, language: "en-US", rate: 1, pitch: 1 },
        },
      ],
    },
  };
}

function sequence(preload_next: boolean): ComicSequence {
  return {
    id: "opening-test",
    case_id: "TEST_CASE",
    case_version: "1.0.0",
    kind: "OPENING",
    skippable: true,
    pages: [],
    variants: {},
    fictionalization_statement: "Fictional case.",
    reduced_motion_behavior: "Still panels.",
    preload_next,
    audio_asset_ids: [],
    comic: {
      version: "1.0.0",
      music: { enabled: false, url: "", volume: 0, loop: false },
      voice: { enabled: false, language: "en-US", rate: 1, pitch: 1 },
      defaults: { duration_ms: 4000, transition: "fade", effect: "still", typewriter: { chars_per_second: 30, cursor: true } },
      characters: {},
    },
  };
}

describe("PanelByPanelComic", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("preloads the next panel's timeline image", () => {
    const imageSources: string[] = [];
    const OriginalImage = window.Image;
    class PreloadImage {
      decoding = "sync";
      set src(value: string) { imageSources.push(value); }
    }
    Object.defineProperty(window, "Image", { configurable: true, value: PreloadImage });
    try {
      render(<PanelByPanelComic pages={[page("one", "/one.png"), page("two", "/two.png", "/two-timeline.png")] } sequence={sequence(true)} />);
      expect(imageSources).toEqual(["/two-timeline.png"]);
    } finally {
      Object.defineProperty(window, "Image", { configurable: true, value: OriginalImage });
    }
  });

  it("uses the approved drawn comic sheet for the migrated case art", () => {
    render(<PanelByPanelComic pages={[page("P2_OPENING_01", "/legacy.png")]} sequence={sequence(false)} />);

    expect(screen.getByRole("img", { name: "Alt for P2_OPENING_01" })).toHaveAttribute(
      "src",
      "/assets/comics/P2_OPEN_1.png",
    );
  });

  it("routes every dynamic narrative sheet through the drawn art inventory", () => {
    const manifest = comicSheetManifestForTest() as { sheets: Record<string, { asset: string }> };
    for (const sheetId of COMIC_ART_SHEET_IDS) {
      const [pathId, side, sheet] = sheetId.split("_");
      const kind = side === "OPEN" ? "OPENING" : "CLOSING";
      const { unmount } = render(
        <PanelByPanelComic
          pages={[page(`${pathId}_${kind}_01`, "/legacy.png")]}
          sequence={{ ...sequence(false), kind }}
          currentIndex={sheet === "2" ? 6 : 0}
        />,
      );
      expect(screen.getByRole("img", { name: /Alt for/ })).toHaveAttribute("src", manifest.sheets[sheetId].asset);
      unmount();
    }
  });

  it("keeps the transcript available when a panel image fails", () => {
    render(<PanelByPanelComic pages={[page("one", "/missing.png")]} sequence={sequence(false)} />);

    fireEvent.error(screen.getByAltText("Alt for one"));

    expect(screen.getByText("Illustration unavailable. The transcript remains available to read.")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Open transcript"));
    expect(screen.getByText(/Transcript for one/)).toBeInTheDocument();
  });

  it("keeps the transcript readable when an immersive panel image fails", () => {
    render(<PanelByPanelComic pages={[page("one", "/missing.png")]} sequence={sequence(false)} immersive />);

    fireEvent.error(screen.getByAltText("Alt for one"));

    expect(screen.getByRole("region", { name: "Fallback for Alt for one" })).toBeVisible();
    expect(screen.getByText(/Transcript for one/)).toBeVisible();
    expect(screen.getByText(/DETECTIVE: A bounded question/)).toBeVisible();
  });

  it("exposes deterministic comic identity and progress to the player", () => {
    render(<PanelByPanelComic pages={[page("one", "/one.png"), page("two", "/two.png")]} sequence={sequence(false)} immersive />);

    const comic = screen.getByLabelText("Panel by panel comic player");
    expect(comic).toHaveAttribute("data-comic-index", "0");
    expect(comic).toHaveAttribute("data-comic-page-id", "one");
    expect(comic).toHaveAttribute("data-comic-page-count", "2");

    fireEvent.click(screen.getByRole("img", { name: "Alt for one" }).parentElement!);
    expect(comic).toHaveAttribute("data-comic-index", "1");
    expect(comic).toHaveAttribute("data-comic-page-id", "two");
  });

  it("renders comic dialogue bubbles over the artwork", () => {
    render(<PanelByPanelComic pages={[page("one", "/one.png")]} sequence={sequence(false)} />);

    expect(screen.getByText("A bounded question.")).toBeInTheDocument();
    expect(screen.getByText("Then read the links.")).toBeInTheDocument();
    expect(document.querySelectorAll(".panel-by-panel__bubble")).toHaveLength(2);
    expect(document.querySelector(".panel-by-panel__bubble")).toHaveStyle({ left: "10%", top: "10%" });
  });

  it("preserves bubble semantics for embedded dialogue metadata", () => {
    const embedded = page("embedded", "/embedded.png");
    render(<PanelByPanelComic pages={[embedded]} sequence={sequence(false)} />);

    expect(screen.getByRole("note", { name: /DETECTIVE: A bounded question/i })).toBeInTheDocument();
    expect(screen.getByRole("note", { name: /PARTNER: Then read the links/i })).toBeInTheDocument();
  });

  it("keeps bubbles visible when generated artwork has no embedded dialogue", () => {
    const generated = page("generated", "/generated.png");
    render(<PanelByPanelComic pages={[generated]} sequence={sequence(false)} />);

    expect(screen.getByRole("img", { name: "Alt for generated" })).toBeInTheDocument();
    expect(screen.getByText("A bounded question.")).toBeInTheDocument();
  });

  it("turns portrait comic sheets into navigable vignettes", () => {
    render(<PanelByPanelComic pages={[page("T1_OPENING_01", "/sheet.png")]} sequence={sequence(false)} showNavigation />);

    const image = screen.getByAltText("Alt for T1_OPENING_01");
    Object.defineProperty(image, "naturalWidth", { configurable: true, value: 800 });
    Object.defineProperty(image, "naturalHeight", { configurable: true, value: 1400 });
    fireEvent.load(image);

    expect(screen.getByText(/Vignette 1 of 6/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Next vignette" })).toBeEnabled();
    fireEvent.click(screen.getByRole("button", { name: "Next vignette" }));
    expect(screen.getByText(/Vignette 2 of 6/)).toBeInTheDocument();
  });

  it("advances one complete vignette per immersive input", async () => {
    const onIndexChange = vi.fn();
    const onComplete = vi.fn();
    render(<PanelByPanelComic pages={[page("one", "/one.png"), page("two", "/two.png")] } sequence={sequence(false)} immersive onIndexChange={onIndexChange} onComplete={onComplete} />);

    expect(screen.getByRole("img", { name: "Alt for one" })).toBeVisible();
    fireEvent.click(screen.getByRole("img", { name: "Alt for one" }).parentElement!);
    await waitFor(() => expect(onIndexChange).toHaveBeenCalledWith(1));
    expect(screen.getByRole("img", { name: "Alt for two" })).toBeVisible();
    fireEvent.keyDown(window, { key: "a" });
    expect(onComplete).toHaveBeenCalledOnce();
  });

  it("maps immersive pages to the matching frame in a composite sheet", async () => {
    const onIndexChange = vi.fn();
    render(<PanelByPanelComic pages={[page("T1_OPENING_01", "/sheet.png"), page("T1_OPENING_02", "/sheet.png")] } sequence={sequence(false)} immersive onIndexChange={onIndexChange} />);

    const image = screen.getByRole("img", { name: "Alt for T1_OPENING_01" });
    Object.defineProperty(image, "naturalWidth", { configurable: true, value: 800 });
    Object.defineProperty(image, "naturalHeight", { configurable: true, value: 1400 });
    fireEvent.load(image);
    fireEvent.click(screen.getByRole("img", { name: "Alt for T1_OPENING_01" }).parentElement!);

    await waitFor(() => expect(onIndexChange).toHaveBeenCalledWith(1));
    expect(document.querySelector(".panel-by-panel")).toHaveAttribute("data-comic-frame", "1");
  });

  it("does not autoplay immersive vignettes", () => {
    vi.useFakeTimers();
    const onIndexChange = vi.fn();
    render(<PanelByPanelComic pages={[page("one", "/one.png"), page("two", "/two.png")] } sequence={sequence(false)} immersive onIndexChange={onIndexChange} />);

    vi.advanceTimersByTime(10_000);
    expect(onIndexChange).not.toHaveBeenCalled();
    vi.useRealTimers();
  });

  it("skips the immersive comic with Escape", () => {
    const onSkip = vi.fn();
    render(<PanelByPanelComic pages={[page("one", "/one.png")]} sequence={sequence(false)} immersive onSkip={onSkip} />);

    fireEvent.keyDown(window, { key: "Escape" });
    expect(onSkip).toHaveBeenCalledOnce();
  });
});
