import { useCallback, useEffect, useRef, useState, type CSSProperties } from "react";
import type { ComicBubble, ComicPage, ComicSequence } from "../api/contracts";
import { AudioManager } from "./audio";
import { AUDIO_SOURCES } from "./audioSources";
import { COMIC_ART_SHEET_IDS, COMIC_SHEET_FRAME_COUNT, resolveComicSheetFrame, type ComicSheetFrame } from "./comicSheetManifest";

export { COMIC_ART_SHEET_IDS } from "./comicSheetManifest";
export { comicSheetManifestForTest } from "./comicSheetManifest";

interface Props {
  pages: ComicPage[];
  sequence: ComicSequence;
  currentIndex?: number;
  onIndexChange?: (index: number) => void;
  showNavigation?: boolean;
  onImageError?: (pageId: string) => void;
  audioManager?: AudioManager;
  immersive?: boolean;
  onComplete?: () => void;
  onSkip?: () => void;
}

const COMIC_PACING_FACTOR = 1.22;

function safeBubblePosition(position: ComicBubble["position"]): ComicBubble["position"] {
  // Comic YAML positions are top-left percentages. Keep a small safe margin
  // so a future case cannot place dialogue outside the vignette.
  const w = Math.min(78, Math.max(18, position.w));
  const h = Math.min(44, Math.max(10, position.h));
  return {
    ...position,
    w,
    h,
    x: Math.min(98 - w, Math.max(2, position.x)),
    y: Math.min(98 - h, Math.max(2, position.y)),
  };
}

function requestedSheetIndex(page: ComicPage | undefined, fallback: number): number {
  const pageIndex = page?.timeline?.sheet_page_index;
  if (typeof pageIndex === "number" && Number.isFinite(pageIndex)) return Math.max(0, pageIndex);
  const frame = page?.timeline?.sheet_frame;
  return typeof frame === "number" && Number.isFinite(frame) ? Math.max(0, frame - 1) : fallback;
}

export function PanelByPanelComic({ pages, sequence, currentIndex, onIndexChange, showNavigation = false, onImageError, audioManager, immersive = false, onComplete, onSkip }: Props) {
  const [fallbackAudioManager] = useState(() => new AudioManager());
  const manager = audioManager ?? fallbackAudioManager;
  const [audioPreferences, setAudioPreferences] = useState(() => manager.snapshot());
  const [internalIndex, setInternalIndex] = useState(0);
  const [playing, setPlaying] = useState(immersive);
  const [elapsed, setElapsed] = useState(0);
  const [imageFailed, setImageFailed] = useState(false);
  const [sheetFrame, setSheetFrame] = useState(0);
  const audioRef = useRef<HTMLAudioElement>(null);
  const index = currentIndex ?? internalIndex;
  const page = pages[Math.min(Math.max(index, 0), pages.length - 1)];
  const timeline = page?.timeline;
  const sheetLookupIndex = pages.length === 1 ? (currentIndex ?? sheetFrame) : requestedSheetIndex(page, index);
  const resolvedSheet: ComicSheetFrame | null = page
    ? resolveComicSheetFrame(page.id, sequence.kind, sheetLookupIndex)
    : null;
  const imageSource = resolvedSheet?.asset ?? timeline?.image_url ?? page?.image_url ?? "";
  const isComicSheet = Boolean(resolvedSheet);
  const isCompositeFrameMode = isComicSheet && pages.length === 1;
  const crop = resolvedSheet?.crop;
  const cropWidth = crop ? crop.bottom_right.x - crop.top_left.x : 1;
  const cropHeight = crop ? crop.bottom_right.y - crop.top_left.y : 1;
  const cropImageStyle = crop ? {
    width: `${100 / cropWidth}%`,
    height: `${100 / cropHeight}%`,
    left: `${-(100 * crop.top_left.x / cropWidth)}%`,
    top: `${-(100 * crop.top_left.y / cropHeight)}%`,
  } : undefined;
  const stageStyle = crop ? { "--comic-crop-ratio": `${cropWidth / cropHeight}` } as CSSProperties : undefined;
  const music = sequence.comic ? {
    ...sequence.comic.music,
    url: AUDIO_SOURCES[sequence.kind === "OPENING" ? "radio-case-open" : "radio-case-close"],
  } : undefined;
  const audioEnabled = !audioPreferences.muted && !audioPreferences.reducedSensory && audioPreferences.master > 0;
  const visibleBubbles = (timeline?.bubbles ?? []).filter((bubble) => !resolvedSheet?.embeddedDialogue && (immersive || (elapsed >= bubble.appear_ms && elapsed <= bubble.appear_ms + bubble.visible_ms)));
  const transcriptText = `${page?.transcript || page?.narration || ""}${timeline?.bubbles?.length ? ` ${timeline.bubbles.map((bubble) => `${bubble.speaker}: ${bubble.text}`).join(" ")}` : ""}`.trim();
  useEffect(() => manager.subscribe((event) => {
    if (event.type === "PREFERENCES_CHANGED" || event.type === "MUTE_CHANGED") setAudioPreferences(manager.snapshot());
  }), [manager]);

  const setIndex = (next: number) => {
    const bounded = Math.min(Math.max(next, 0), pages.length - 1);
    onIndexChange?.(bounded);
    if (currentIndex === undefined) setInternalIndex(bounded);
    setElapsed(0);
    setImageFailed(false);
    const nextPage = pages[bounded];
    const nextFrame = nextPage ? resolveComicSheetFrame(nextPage.id, sequence.kind, pages.length === 1 ? 0 : requestedSheetIndex(nextPage, bounded))?.frame ?? 0 : 0;
    setSheetFrame(nextFrame);
    setPlaying(immersive);
  };

  useEffect(() => {
    setElapsed(0);
    setImageFailed(false);
    setSheetFrame(resolveComicSheetFrame(page?.id ?? "", sequence.kind, pages.length === 1 ? (currentIndex ?? 0) : requestedSheetIndex(page, index))?.frame ?? 0);
    setPlaying(immersive);
  }, [currentIndex, immersive, index, page?.id, pages.length, sequence.kind]);

  useEffect(() => {
    if (!sequence.preload_next || typeof window === "undefined") return;
    const nextPage = pages[index + 1];
    if (!nextPage) return;
    const nextImage = new window.Image();
    nextImage.decoding = "async";
    nextImage.src = resolveComicSheetFrame(nextPage.id, sequence.kind, requestedSheetIndex(nextPage, index + 1))?.asset ?? nextPage.timeline?.image_url ?? nextPage.image_url;
  }, [index, pages, sequence.preload_next]);

  useEffect(() => {
    // The immersive game presentation is gesture-driven: one input advances
    // one complete vignette. Its background music may continue, but the
    // vignette itself must never advance on a timer.
    if (!playing || immersive) return;
    const started = performance.now();
    const timer = window.setInterval(() => {
      const next = performance.now() - started + elapsed;
      const duration = Math.round((timeline?.duration_ms ?? 4000) * COMIC_PACING_FACTOR);
      if (next >= duration) {
        setElapsed(duration);
        if (index < pages.length - 1) setIndex(index + 1);
        else setPlaying(false);
        return;
      }
      if (isCompositeFrameMode) {
        setSheetFrame(Math.min(5, Math.floor((next / duration) * 6)));
      }
      setElapsed(next);
    }, 40);
    return () => window.clearInterval(timer);
    // The timer is intentionally scoped to the current panel. Updating elapsed must not restart it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [immersive, isCompositeFrameMode, playing, index, pages.length, timeline?.duration_ms]);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio || !music?.enabled) return;
    audio.volume = audioEnabled ? Math.min(1, audioPreferences.master * audioPreferences.music * music.volume) : 0;
    audio.loop = music.loop;
    if (playing && audioEnabled) void audio.play().catch(() => undefined);
    else audio.pause();
    return () => audio.pause();
  }, [audioEnabled, audioPreferences.master, audioPreferences.music, music, playing]);

  useEffect(() => () => { audioRef.current?.pause(); }, []);

  const advanceOrReveal = useCallback(() => {
    if (!immersive) return;
    if (index < pages.length - 1) {
      setIndex(index + 1);
      return;
    }
    onComplete?.();
  }, [immersive, index, onComplete, pages.length]);

  useEffect(() => {
    if (!immersive) return;
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        if (!onSkip) return;
        event.preventDefault();
        onSkip();
        return;
      }
      if (event.metaKey || event.ctrlKey || event.altKey || event.key === "Shift" || event.key === "Tab") return;
      const target = event.target;
      if (target instanceof HTMLElement && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT|BUTTON|A|SUMMARY)$/.test(target.tagName))) return;
      event.preventDefault();
      advanceOrReveal();
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [advanceOrReveal, immersive, onSkip]);

  const movePanel = (direction: -1 | 1) => {
    if (isCompositeFrameMode) {
      const nextFrame = sheetFrame + direction;
      if (nextFrame >= 0 && nextFrame < 6) {
        setSheetFrame(nextFrame);
        setElapsed(Math.round((timeline?.duration_ms ?? 4000) * COMIC_PACING_FACTOR) * (nextFrame / 6));
        setPlaying(false);
        return;
      }
    }
    setIndex(index + direction);
  };

  if (!page) return null;
  return <div className={`panel-by-panel${immersive ? " panel-by-panel--immersive" : ""}`} aria-label="Panel by panel comic player" data-comic-index={index} data-comic-page-id={page.id} data-comic-page-count={pages.length} data-comic-sheet-id={resolvedSheet?.sheetId} data-comic-frame={resolvedSheet?.frame} onClick={immersive ? advanceOrReveal : undefined}>
    <div className={`panel-by-panel__stage effect-${timeline?.effect ?? "still"} transition-${timeline?.transition ?? "fade"}`} data-comic-sheet={isComicSheet ? "true" : undefined} data-comic-embedded-dialogue={resolvedSheet?.embeddedDialogue ? "true" : undefined} data-comic-dialogue-mode={resolvedSheet?.dialogueMode} style={stageStyle} key={`${page.id}-${resolvedSheet?.frame ?? "page"}`}>
      {imageFailed ? <div className="comic-fallback" role="region" aria-label={`Fallback for ${page.alt_text}`}><span aria-hidden="true">🐾</span><p>Illustration unavailable. The transcript remains available to read.</p>{immersive ? <p className="comic-transcript comic-fallback__transcript">{transcriptText}</p> : null}</div> : isComicSheet && crop ? <div className="panel-by-panel__crop" data-comic-crop="true" data-crop-frame={resolvedSheet?.frame} style={{ "--comic-crop-ratio": `${cropWidth / cropHeight}` } as CSSProperties}><img data-optional-asset="true" src={imageSource} alt={page.alt_text} style={cropImageStyle} onError={() => { setImageFailed(true); onImageError?.(page.id); }} /></div> : <img data-optional-asset="true" src={imageSource} alt={page.alt_text} onError={() => { setImageFailed(true); onImageError?.(page.id); }} />}
      {visibleBubbles.length > 0 ? <div className="panel-by-panel__bubbles" aria-label="Comic dialogue">
        {visibleBubbles.map((bubble) => {
          const position = safeBubblePosition(bubble.position);
          return <div
            className={`panel-by-panel__bubble panel-by-panel__bubble--${bubble.style}`}
            key={bubble.id}
            role="note"
            aria-label={`${bubble.speaker}: ${bubble.text}`}
            style={{ left: `${position.x}%`, top: `${position.y}%`, width: `${position.w}%`, minHeight: `${position.h}%`, "--bubble-origin-x": `${bubble.origin.x}%`, "--bubble-origin-y": `${bubble.origin.y}%` } as CSSProperties}
          >
            <span className="panel-by-panel__bubble-speaker">{bubble.speaker}</span>
            <span>{bubble.text}</span>
          </div>;
        })}
      </div> : null}
    </div>
    {immersive ? <p className="sr-only" role="status" aria-live="polite">Vignette {index + 1} of {pages.length}. Press any key or click to continue. Press Escape to skip the comic.</p> : <>
      <div className="panel-by-panel__toolbar">
        <span className="comic-progress">Panel {index + 1} of {pages.length}{isComicSheet ? ` · Vignette ${(resolvedSheet?.frame ?? sheetFrame) + 1} of 6` : ""}</span>
        <button className="button secondary" type="button" onClick={() => setPlaying((value) => !value)}>{playing ? "Pause comic" : "Play comic"}</button>
        <button className="button secondary" type="button" onClick={() => { setElapsed(0); setSheetFrame(0); setPlaying(true); }}>Replay panel</button>
        {showNavigation ? <>
          <button className="button secondary" type="button" disabled={index === 0 && (!isComicSheet || sheetFrame === 0)} onClick={() => movePanel(-1)}>{isComicSheet ? "Previous vignette" : "Previous panel"}</button>
        <button className="button secondary" type="button" disabled={index === pages.length - 1 && (!isComicSheet || sheetFrame === COMIC_SHEET_FRAME_COUNT - 1)} onClick={() => movePanel(1)}>{isComicSheet ? "Next vignette" : "Next panel"}</button>
        </> : null}
      </div>
      <p className="panel-by-panel__caption">{timeline?.caption ?? page.caption ?? page.narration}</p>
      <details>
        <summary>Open transcript</summary>
      <p className="comic-transcript">{transcriptText}</p>
      </details>
    </>}
    {music?.enabled ? <audio ref={audioRef} src={music.url} preload="metadata" aria-label="Comic background music" /> : null}
  </div>;
}
