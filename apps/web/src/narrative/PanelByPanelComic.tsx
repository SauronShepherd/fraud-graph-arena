import { useCallback, useEffect, useRef, useState } from "react";
import type { ComicPage, ComicSequence } from "../api/contracts";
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

export function PanelByPanelComic({ pages, sequence, currentIndex, onIndexChange, showNavigation = false, onImageError, audioManager, immersive = false, onComplete, onSkip }: Props) {
  const [fallbackAudioManager] = useState(() => new AudioManager());
  const manager = audioManager ?? fallbackAudioManager;
  const [audioPreferences, setAudioPreferences] = useState(() => manager.snapshot());
  const [internalIndex, setInternalIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [imageFailed, setImageFailed] = useState(false);
  const audioRef = useRef<HTMLAudioElement>(null);
  const index = currentIndex ?? internalIndex;
  const page = pages[Math.min(Math.max(index, 0), pages.length - 1)];
  const timeline = page?.timeline;
  const imageSource = timeline?.image_url ?? page?.image_url ?? "";
  const music = sequence.comic ? {
    ...sequence.comic.music,
    url: AUDIO_SOURCES[sequence.kind === "OPENING" ? "radio-case-open" : "radio-case-close"],
  } : undefined;
  const audioEnabled = !audioPreferences.muted && !audioPreferences.reducedSensory && audioPreferences.master > 0;
  useEffect(() => manager.subscribe((event) => {
    if (event.type === "PREFERENCES_CHANGED" || event.type === "MUTE_CHANGED") setAudioPreferences(manager.snapshot());
  }), [manager]);

  const setIndex = (next: number) => {
    const bounded = Math.min(Math.max(next, 0), pages.length - 1);
    onIndexChange?.(bounded);
    if (currentIndex === undefined) setInternalIndex(bounded);
    setImageFailed(false);
    setPlaying(true);
  };

  useEffect(() => {
    setImageFailed(false);
  }, [index]);

  useEffect(() => {
    if (!sequence.preload_next || typeof window === "undefined") return;
    const nextPage = pages[index + 1];
    if (!nextPage) return;
    const nextImage = new window.Image();
    nextImage.decoding = "async";
    nextImage.src = nextPage.timeline?.image_url ?? nextPage.image_url;
  }, [index, pages, sequence.preload_next]);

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
    if (index < pages.length - 1) {
      setIndex(index + 1);
      return;
    }
    onComplete?.();
  }, [immersive, index, onComplete, pages.length]);

  useEffect(() => {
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
  }, [advanceOrReveal, onSkip]);

  if (!page) return null;
  return <div className="panel-by-panel panel-by-panel--immersive" aria-label="Panel by panel comic player" onClick={advanceOrReveal}>
    <div className={`panel-by-panel__stage effect-${timeline?.effect ?? "still"} transition-${timeline?.transition ?? "fade"}`} key={page.id}>
      {imageFailed ? <div className="comic-fallback" role="img" aria-label={page.alt_text}><span aria-hidden="true">🐾</span><p>Illustration unavailable.</p></div> : <img src={imageSource} alt={page.alt_text} onError={() => { setImageFailed(true); onImageError?.(page.id); }} />}
    </div>
    <p className="sr-only" role="status" aria-live="polite">Vignette {index + 1} of {pages.length}. Press any key or click to continue. Press Escape to skip the comic.</p>
    {music?.enabled ? <audio ref={audioRef} src={music.url} preload="metadata" aria-label="Comic background music" /> : null}
  </div>;
}
