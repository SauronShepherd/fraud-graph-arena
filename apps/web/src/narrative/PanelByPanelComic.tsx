import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import type { ComicBubble, ComicPage, ComicSequence } from "../api/contracts";
import { AudioManager } from "./audio";
import { LEGACY_AUDIO_SOURCES } from "./legacyAssets";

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

export function PanelByPanelComic({ pages, sequence, currentIndex, onIndexChange, showNavigation = false, onImageError, audioManager, immersive = false, onComplete, onSkip }: Props) {
  const [fallbackAudioManager] = useState(() => new AudioManager());
  const manager = audioManager ?? fallbackAudioManager;
  const [audioPreferences, setAudioPreferences] = useState(() => manager.snapshot());
  const [internalIndex, setInternalIndex] = useState(0);
  const [bubbleCursor, setBubbleCursor] = useState(0);
  const [playing, setPlaying] = useState(immersive);
  const [revealed, setRevealed] = useState(!immersive);
  const [elapsed, setElapsed] = useState(0);
  const [imageFailed, setImageFailed] = useState(false);
  const [imageShape, setImageShape] = useState<"unknown" | "wide" | "portrait">("unknown");
  const [sheetFrame, setSheetFrame] = useState(0);
  const audioRef = useRef<HTMLAudioElement>(null);
  const lastSpokenBubble = useRef<string | null>(null);
  const index = currentIndex ?? internalIndex;
  const page = pages[Math.min(Math.max(index, 0), pages.length - 1)];
  const timeline = page?.timeline;
  const imageSource = timeline?.image_url ?? page?.image_url ?? "";
  const isComicSheet = imageShape === "portrait";
  const embeddedDialogue = Boolean(timeline?.embedded_dialogue);
  const sheetColumn = sheetFrame % 2;
  const sheetRow = Math.floor(sheetFrame / 2);
  const sheetRowHeight = 100 / 3;
  const music = sequence.comic ? {
    ...sequence.comic.music,
    url: LEGACY_AUDIO_SOURCES[sequence.kind === "OPENING" ? "radio-case-open" : "radio-case-close"],
  } : undefined;
  const audioEnabled = !audioPreferences.muted && !audioPreferences.reducedSensory && audioPreferences.master > 0;
  const voiceEnabled = audioEnabled && audioPreferences.voice > 0;
  const bubbles = useMemo<ComicBubble[]>(() => {
    if (!page) return [];
    // Supplied legacy sheets already contain their final speech balloons. An
    // additional overlay would duplicate the dialogue and obscure the art;
    // the scripted bubbles remain available through the transcript instead.
    if (timeline?.embedded_dialogue) return [];
    const typewriter = sequence.comic?.defaults.typewriter ?? { chars_per_second: 30, cursor: true };
    const voice = sequence.comic?.voice ?? { enabled: false, language: "en-US", rate: 1, pitch: 1 };
    const narrator: ComicBubble = {
      id: `${page.id}-narrator`, speaker: "NARRATOR", text: page.narration, appear_ms: 0,
      visible_ms: Math.round((timeline?.duration_ms ?? sequence.comic?.defaults.duration_ms ?? 4000) * COMIC_PACING_FACTOR),
      position: { x: 8, y: 78, w: 84, h: 15 }, origin: { x: 50, y: 0 }, style: "caption",
      typewriter, voice,
    };
    if (!timeline?.bubbles?.length) return [narrator];
    return timeline.bubbles.some((bubble) => bubble.speaker.toLowerCase() === "narrator") || isComicSheet ? timeline.bubbles : [narrator, ...timeline.bubbles];
  }, [isComicSheet, page, sequence.comic, timeline]);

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
    setSheetFrame(0);
    setBubbleCursor(0);
    setRevealed(!immersive);
    setPlaying(immersive);
  };

  useEffect(() => {
    setElapsed(0);
    setImageFailed(false);
    setImageShape("unknown");
    setSheetFrame(0);
    lastSpokenBubble.current = null;
    setBubbleCursor(0);
    setRevealed(!immersive);
    setPlaying(immersive);
  }, [immersive, index]);

  useEffect(() => {
    if (!sequence.preload_next || typeof window === "undefined") return;
    const nextPage = pages[index + 1];
    if (!nextPage) return;
    const nextImage = new window.Image();
    nextImage.decoding = "async";
    nextImage.src = nextPage.timeline?.image_url ?? nextPage.image_url;
  }, [index, pages, sequence.preload_next]);

  useEffect(() => {
    if (!playing) return;
    const started = performance.now();
    const timer = window.setInterval(() => {
      const next = performance.now() - started + elapsed;
      const duration = Math.round((timeline?.duration_ms ?? 4000) * COMIC_PACING_FACTOR);
      if (next >= duration) {
        setElapsed(duration);
        if (immersive) {
          setRevealed(true);
          setPlaying(false);
        } else if (index < pages.length - 1) setIndex(index + 1);
        else setPlaying(false);
        return;
      }
      if (isComicSheet) {
        setSheetFrame(Math.min(COMIC_SHEET_FRAME_COUNT - 1, Math.floor((next / duration) * COMIC_SHEET_FRAME_COUNT)));
      }
      // Immersive mode is deliberately click/key driven.  Advancing by
      // appear_ms here made panels whose bubbles shared the same timestamp
      // jump straight to the last line before the player could read them.
      // The player must reveal the current line and explicitly continue.
      if (!immersive && bubbles.length > 1) {
        const scheduledIndex = bubbles.reduce((current, bubble, bubbleIndex) => next >= bubble.appear_ms ? bubbleIndex : current, 0);
        setBubbleCursor((value) => value === scheduledIndex ? value : scheduledIndex);
      }
      setElapsed(next);
    }, 40);
    return () => window.clearInterval(timer);
    // The timer is intentionally scoped to the current panel. Updating elapsed must not restart it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [bubbleCursor, bubbles, immersive, isComicSheet, playing, index, pages.length, timeline?.duration_ms]);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio || !music?.enabled) return;
    audio.volume = audioEnabled ? Math.min(1, audioPreferences.master * audioPreferences.music * music.volume) : 0;
    audio.loop = music.loop;
    if (playing && audioEnabled) void audio.play().catch(() => undefined);
    else audio.pause();
    return () => audio.pause();
  }, [audioEnabled, audioPreferences.master, audioPreferences.music, music, playing]);

  const activeBubbles = useMemo(() => {
    if (!bubbles.length) return [];
    const bubble = !immersive && playing
      ? bubbles[bubbles.reduce((current, item, bubbleIndex) => elapsed >= item.appear_ms ? bubbleIndex : current, 0)]
      : bubbles[Math.min(bubbleCursor, Math.max(0, bubbles.length - 1))];
    if (!bubble) return [];
    if (!isComicSheet) return [bubble];
    {
      const frameLeft = sheetColumn * 50;
      const frameTop = sheetRow * sheetRowHeight;
      const centerX = bubble.position.x + bubble.position.w / 2;
      const centerY = bubble.position.y + bubble.position.h / 2;
      if (centerX < frameLeft || centerX > frameLeft + 50 || centerY < frameTop || centerY > frameTop + sheetRowHeight) return [];
      return [{
        ...bubble,
        position: {
          ...bubble.position,
          x: (bubble.position.x - frameLeft) * 2,
          y: (bubble.position.y - frameTop) * 3,
          w: Math.min(54, Math.max(28, bubble.position.w * 1.25)),
          h: Math.min(34, Math.max(15, bubble.position.h * 1.25)),
        },
      }];
    }
  }, [bubbleCursor, bubbles, elapsed, immersive, isComicSheet, playing, sheetColumn, sheetRow, sheetRowHeight]);

  useEffect(() => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    if (!playing || !voiceEnabled || !sequence.comic?.voice.enabled) {
      window.speechSynthesis.cancel();
      return;
    }
    const bubble = activeBubbles[activeBubbles.length - 1];
    if (!bubble || !bubble.voice.enabled || lastSpokenBubble.current === bubble.id) return () => window.speechSynthesis.cancel();
    lastSpokenBubble.current = bubble.id;
    const utterance = new SpeechSynthesisUtterance(bubble.text);
    utterance.lang = bubble.voice.language || sequence.comic.voice.language;
    utterance.rate = bubble.voice.rate || sequence.comic.voice.rate;
    utterance.pitch = bubble.voice.pitch || sequence.comic.voice.pitch;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);
    return () => window.speechSynthesis.cancel();
  }, [activeBubbles, playing, sequence.comic, voiceEnabled]);

  useEffect(() => () => {
    audioRef.current?.pause();
    if (typeof window !== "undefined" && "speechSynthesis" in window) window.speechSynthesis.cancel();
  }, []);

  function visibleText(text: string, appearMs: number, charsPerSecond: number) {
    if (!immersive || !playing || revealed) return text;
    const count = Math.max(0, Math.floor(((elapsed - appearMs) / 1000) * charsPerSecond));
    return text.slice(0, count);
  }

  const revealCurrent = useCallback(() => {
    setRevealed(true);
    setPlaying(false);
  }, []);

  const advanceOrReveal = useCallback(() => {
    if (!immersive) return;
    if (!revealed) {
      revealCurrent();
      return;
    }
    if (bubbleCursor < bubbles.length - 1) {
      const nextBubble = bubbles[bubbleCursor + 1];
      setBubbleCursor((value) => Math.min(value + 1, bubbles.length - 1));
      setElapsed(Math.max(elapsed, nextBubble.appear_ms));
      setRevealed(false);
      setPlaying(true);
      return;
    }
    if (index < pages.length - 1) {
      setIndex(index + 1);
      return;
    }
    onComplete?.();
  }, [bubbleCursor, bubbles, elapsed, immersive, index, onComplete, pages.length, revealCurrent, revealed]);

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
  return <div className={`panel-by-panel${immersive ? " panel-by-panel--immersive" : ""}`} aria-label="Panel by panel comic player" data-embedded-dialogue={embeddedDialogue ? "true" : undefined} onClick={immersive ? advanceOrReveal : undefined}>
    <div className={`panel-by-panel__stage effect-${timeline?.effect ?? "still"} transition-${timeline?.transition ?? "fade"}`} data-comic-sheet={isComicSheet ? "true" : undefined} style={{ "--sheet-offset-x": `${sheetColumn * -50}%`, "--sheet-offset-y": `${sheetRow * -sheetRowHeight}%` } as CSSProperties} key={page.id}>
      {imageFailed ? <div className="comic-fallback" role="img" aria-label={page.alt_text}><span aria-hidden="true">🐾</span><p>Illustration unavailable. The transcript remains available to read.</p></div> : <img src={imageSource} alt={page.alt_text} onLoad={(event) => { const { naturalWidth, naturalHeight } = event.currentTarget; setImageShape(naturalHeight > naturalWidth * 1.1 ? "portrait" : "wide"); }} onError={() => { setImageFailed(true); onImageError?.(page.id); }} />}
      <div className="panel-by-panel__bubbles" aria-live="polite">
        {activeBubbles.map((bubble) => <div key={bubble.id} className={`comic-bubble comic-bubble--${bubble.style}`} style={{ "--bubble-x": `${bubble.position.x}%`, "--bubble-y": `${bubble.position.y}%`, "--bubble-w": `${bubble.position.w}%`, "--bubble-h": `${bubble.position.h}%`, "--origin-x": `${bubble.origin.x}%`, "--origin-y": `${bubble.origin.y}%` } as CSSProperties}>
          <span className="comic-bubble__speaker">{bubble.speaker}</span>
          <span>{visibleText(bubble.text, bubble.appear_ms, bubble.typewriter.chars_per_second)}{playing && bubble.typewriter.cursor ? <span aria-hidden="true" className="comic-bubble__cursor">▌</span> : null}</span>
        </div>)}
      </div>
    </div>
    {immersive ? <p className="sr-only" role="status" aria-live="polite">Panel {index + 1} of {pages.length}. Press any key or click to reveal the complete text, then continue. Press Escape to skip the comic.</p> : <>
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
        <p className="comic-transcript">{page.transcript || page.narration}{timeline?.bubbles?.length ? ` ${timeline.bubbles.map((bubble) => `${bubble.speaker}: ${bubble.text}`).join(" ")}` : ""}</p>
      </details>
    </>}
    {music?.enabled ? <audio ref={audioRef} src={music.url} preload="metadata" aria-label="Comic background music" /> : null}
  </div>;
}
