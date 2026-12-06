import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { PanelByPanelComic } from "./PanelByPanelComic";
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

  it("keeps the transcript available when a panel image fails", () => {
    render(<PanelByPanelComic pages={[page("one", "/missing.png")]} sequence={sequence(false)} />);

    fireEvent.error(screen.getByAltText("Alt for one"));

    expect(screen.getByText("Illustration unavailable. The transcript remains available to read.")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Open transcript"));
    expect(screen.getByText(/Transcript for one/)).toBeInTheDocument();
  });
});
