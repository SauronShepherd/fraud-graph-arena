import { useEffect, useMemo, useRef, useState, type CSSProperties } from "react";
import type { ComicPage, ComicSequence } from "../api/contracts";
import { AudioManager } from "./audio";

interface Props {
  pages: ComicPage[];
  sequence: ComicSequence;
  currentIndex?: number;
  onIndexChange?: (index: number) => void;
  showNavigation?: boolean;
  onImageError?: (pageId: string) => void;
  audioManager?: AudioManager;
}

export function PanelByPanelComic({ pages, sequence, currentIndex, onIndexChange, showNavigation = false, onImageError, audioManager }: Props) {
  const [fallbackAudioManager] = useState(() => new AudioManager());
  const manager = audioManager ?? fallbackAudioManager;
  const [audioPreferences, setAudioPreferences] = useState(() => manager.snapshot());
  const [internalIndex, setInternalIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [imageFailed, setImageFailed] = useState(false);
  const audioRef = useRef<HTMLAudioElement>(null);
  const lastSpokenBubble = useRef<string | null>(null);
  const index = currentIndex ?? internalIndex;
  const page = pages[Math.min(Math.max(index, 0), pages.length - 1)];
  const timeline = page?.timeline;
  const music = sequence.comic?.music;
  const audioEnabled = !audioPreferences.muted && !audioPreferences.reducedSensory && audioPreferences.master > 0;
  const voiceEnabled = audioEnabled && audioPreferences.voice > 0;

  useEffect(() => manager.subscribe((event) => {
    if (event.type === "PREFERENCES_CHANGED" || event.type === "MUTE_CHANGED") setAudioPreferences(manager.snapshot());
  }), [manager]);

  const setIndex = (next: number) => {
    const bounded = Math.min(Math.max(next, 0), pages.length - 1);
    onIndexChange?.(bounded);
    if (currentIndex === undefined) setInternalIndex(bounded);
    setElapsed(0);
    setImageFailed(false);
  };

  useEffect(() => {
    setElapsed(0);
    setImageFailed(false);
    lastSpokenBubble.current = null;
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
    if (!playing) return;
    const started = performance.now();
    const timer = window.setInterval(() => {
      const next = performance.now() - started + elapsed;
      if (next >= (timeline?.duration_ms ?? 4000)) {
        if (index < pages.length - 1) setIndex(index + 1);
        else setPlaying(false);
        return;
      }
      setElapsed(next);
    }, 40);
    return () => window.clearInterval(timer);
    // The timer is intentionally scoped to the current panel. Updating elapsed must not restart it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [playing, index, pages.length, timeline?.duration_ms]);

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
    const bubbles = timeline?.bubbles ?? [];
    if (!playing) return bubbles;
    return bubbles.filter((bubble) => elapsed >= bubble.appear_ms && elapsed < bubble.appear_ms + bubble.visible_ms);
  }, [elapsed, playing, timeline]);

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
    if (!playing) return text;
    const count = Math.max(0, Math.floor(((elapsed - appearMs) / 1000) * charsPerSecond));
    return text.slice(0, count);
  }

  if (!page) return null;
  return <div className="panel-by-panel" aria-label="Panel by panel comic player">
    <div className={`panel-by-panel__stage effect-${timeline?.effect ?? "still"} transition-${timeline?.transition ?? "fade"}`} key={page.id}>
      {imageFailed ? <div className="comic-fallback" role="img" aria-label={page.alt_text}><span aria-hidden="true">🐾</span><p>Illustration unavailable. The transcript remains available to read.</p></div> : <img src={timeline?.image_url ?? page.image_url} alt={page.alt_text} onError={() => { setImageFailed(true); onImageError?.(page.id); }} />}
      <div className="panel-by-panel__bubbles" aria-live="polite">
        {activeBubbles.map((bubble) => <div key={bubble.id} className={`comic-bubble comic-bubble--${bubble.style}`} style={{ "--bubble-x": `${bubble.position.x}%`, "--bubble-y": `${bubble.position.y}%`, "--bubble-w": `${bubble.position.w}%`, "--bubble-h": `${bubble.position.h}%`, "--origin-x": `${bubble.origin.x}%`, "--origin-y": `${bubble.origin.y}%` } as CSSProperties}>
          <span className="comic-bubble__speaker">{bubble.speaker}</span>
          <span>{visibleText(bubble.text, bubble.appear_ms, bubble.typewriter.chars_per_second)}{playing && bubble.typewriter.cursor ? <span aria-hidden="true" className="comic-bubble__cursor">▌</span> : null}</span>
        </div>)}
      </div>
    </div>
    <div className="panel-by-panel__toolbar">
      <span className="comic-progress">Panel {index + 1} of {pages.length}</span>
      <button className="button secondary" type="button" onClick={() => setPlaying((value) => !value)}>{playing ? "Pause comic" : "Play comic"}</button>
      <button className="button secondary" type="button" onClick={() => { setElapsed(0); setPlaying(true); }}>Replay panel</button>
      {showNavigation ? <>
        <button className="button secondary" type="button" disabled={index === 0} onClick={() => setIndex(index - 1)}>Previous panel</button>
        <button className="button secondary" type="button" disabled={index === pages.length - 1} onClick={() => setIndex(index + 1)}>Next panel</button>
      </> : null}
    </div>
    <p className="panel-by-panel__caption">{timeline?.caption ?? page.caption ?? page.narration}</p>
    <details>
      <summary>Open transcript</summary>
      <p className="comic-transcript">{page.transcript || page.narration}{timeline?.bubbles?.length ? ` ${timeline.bubbles.map((bubble) => `${bubble.speaker}: ${bubble.text}`).join(" ")}` : ""}</p>
    </details>
    {music?.enabled ? <audio ref={audioRef} src={music.url} preload="metadata" aria-label="Comic background music" /> : null}
  </div>;
}
