import { useCallback, useEffect, useRef, useState, type CSSProperties } from "react";
import type { ComicBubble, ComicPage, ComicSequence } from "../api/contracts";
import { AudioManager } from "./audio";
import { AUDIO_SOURCES } from "./audioSources";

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

const COMIC_SHEET_FRAME_COUNT = 6;
const COMIC_PACING_FACTOR = 1.22;
export const COMIC_ART_SHEET_IDS = [
  "A1_OPEN_1", "A1_CLOSE_1", "A2_OPEN_1", "A2_CLOSE_1", "A3_OPEN_1", "A3_CLOSE_1", "A4_OPEN_1", "A4_CLOSE_1",
  "P1_OPEN_1", "P1_CLOSE_1", "P1_OPEN_2", "P1_CLOSE_2", "P2_OPEN_1", "P2_CLOSE_1", "P3_OPEN_1", "P3_CLOSE_1",
  "S1_OPEN_1", "S1_CLOSE_1", "S2_OPEN_1", "S2_CLOSE_1", "S3_OPEN_1", "S3_CLOSE_1",
  "T0_OPEN_1", "T0_CLOSE_1", "T1_OPEN_1", "T1_CLOSE_1", "T2_OPEN_1", "T2_CLOSE_1", "T3_OPEN_1", "T3_CLOSE_1",
] as const;
const COMIC_ART_SHEETS = new Set<string>(COMIC_ART_SHEET_IDS);

function staticComicSheetSource(pageId: string, kind: ComicSequence["kind"], index: number): string | null {
  const match = pageId.match(/^([APTS]\d+)/);
  if (!match) return null;
  const sheet = Math.floor(index / COMIC_SHEET_FRAME_COUNT) + 1;
  const side = kind === "OPENING" ? "OPEN" : "CLOSE";
  const sheetId = `${match[1]}_${side}_${sheet}`;
  return `/assets/comics/${sheetId}${COMIC_ART_SHEETS.has(sheetId) ? "_comic" : ""}.png`;
}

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

export function PanelByPanelComic({ pages, sequence, currentIndex, onIndexChange, showNavigation = false, onImageError, audioManager, immersive = false, onComplete, onSkip }: Props) {
  const [fallbackAudioManager] = useState(() => new AudioManager());
  const manager = audioManager ?? fallbackAudioManager;
  const [audioPreferences, setAudioPreferences] = useState(() => manager.snapshot());
  const [internalIndex, setInternalIndex] = useState(0);
  const [playing, setPlaying] = useState(immersive);
  const [elapsed, setElapsed] = useState(0);
  const [imageFailed, setImageFailed] = useState(false);
  const [imageShape, setImageShape] = useState<"unknown" | "wide" | "portrait">("unknown");
  const [sheetFrame, setSheetFrame] = useState(0);
  const audioRef = useRef<HTMLAudioElement>(null);
  const index = currentIndex ?? internalIndex;
  const page = pages[Math.min(Math.max(index, 0), pages.length - 1)];
  const timeline = page?.timeline;
  const sheetSource = page ? staticComicSheetSource(page.id, sequence.kind, index) : null;
  const imageSource = sheetSource ?? timeline?.image_url ?? page?.image_url ?? "";
  const isComicSheet = Boolean(sheetSource) || imageShape === "portrait";
  const sheetColumn = sheetFrame % 2;
  const sheetRow = Math.floor(sheetFrame / 2);
  const sheetRowHeight = 100 / 3;
  const music = sequence.comic ? {
    ...sequence.comic.music,
    url: AUDIO_SOURCES[sequence.kind === "OPENING" ? "radio-case-open" : "radio-case-close"],
  } : undefined;
  const audioEnabled = !audioPreferences.muted && !audioPreferences.reducedSensory && audioPreferences.master > 0;
  const visibleBubbles = (timeline?.bubbles ?? []).filter((bubble) => immersive || (elapsed >= bubble.appear_ms && elapsed <= bubble.appear_ms + bubble.visible_ms));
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
    setImageShape("unknown");
    setSheetFrame(immersive ? bounded % COMIC_SHEET_FRAME_COUNT : 0);
    setPlaying(immersive);
  };

  useEffect(() => {
    setElapsed(0);
    setImageFailed(false);
    setImageShape("unknown");
    setSheetFrame(immersive ? index % COMIC_SHEET_FRAME_COUNT : 0);
    setPlaying(immersive);
  }, [immersive, index]);

  useEffect(() => {
    if (!sequence.preload_next || typeof window === "undefined") return;
    const nextPage = pages[index + 1];
    if (!nextPage) return;
    const nextImage = new window.Image();
    nextImage.decoding = "async";
    nextImage.src = staticComicSheetSource(nextPage.id, sequence.kind, index + 1) ?? nextPage.timeline?.image_url ?? nextPage.image_url;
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
      if (isComicSheet) {
        setSheetFrame(Math.min(COMIC_SHEET_FRAME_COUNT - 1, Math.floor((next / duration) * COMIC_SHEET_FRAME_COUNT)));
      }
      setElapsed(next);
    }, 40);
    return () => window.clearInterval(timer);
    // The timer is intentionally scoped to the current panel. Updating elapsed must not restart it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [immersive, isComicSheet, playing, index, pages.length, timeline?.duration_ms]);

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
    if (isComicSheet) {
      const nextFrame = sheetFrame + direction;
      if (nextFrame >= 0 && nextFrame < COMIC_SHEET_FRAME_COUNT) {
        setSheetFrame(nextFrame);
        setElapsed(Math.round((timeline?.duration_ms ?? 4000) * COMIC_PACING_FACTOR) * (nextFrame / COMIC_SHEET_FRAME_COUNT));
        setPlaying(false);
        return;
      }
    }
    setIndex(index + direction);
  };

  if (!page) return null;
  return <div className={`panel-by-panel${immersive ? " panel-by-panel--immersive" : ""}`} aria-label="Panel by panel comic player" data-comic-index={index} data-comic-page-id={page.id} data-comic-page-count={pages.length} onClick={immersive ? advanceOrReveal : undefined}>
    <div className={`panel-by-panel__stage effect-${timeline?.effect ?? "still"} transition-${timeline?.transition ?? "fade"}`} data-comic-sheet={isComicSheet ? "true" : undefined} style={{ "--sheet-offset-x": `${sheetColumn * -50}%`, "--sheet-offset-y": `${sheetRow * -sheetRowHeight}%` } as CSSProperties} key={page.id}>
      {imageFailed ? <div className="comic-fallback" role="region" aria-label={`Fallback for ${page.alt_text}`}><span aria-hidden="true">🐾</span><p>Illustration unavailable. The transcript remains available to read.</p>{immersive ? <p className="comic-transcript comic-fallback__transcript">{transcriptText}</p> : null}</div> : <img data-optional-asset="true" src={imageSource} alt={page.alt_text} onLoad={(event) => { const { naturalWidth, naturalHeight } = event.currentTarget; setImageShape(naturalHeight > naturalWidth * 1.05 ? "portrait" : "wide"); }} onError={() => { setImageFailed(true); onImageError?.(page.id); }} />}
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
        <span className="comic-progress">Panel {index + 1} of {pages.length}{isComicSheet ? ` · Vignette ${sheetFrame + 1} of ${COMIC_SHEET_FRAME_COUNT}` : ""}</span>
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
