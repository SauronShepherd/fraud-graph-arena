import { useEffect, useRef, useState } from "react";
import { AdaptiveRadioModel, AdaptiveRadioPlayer, loadSongCatalog } from "./adaptiveRadio";
import type { AudioManager } from "./audio";

interface Props {
  manager: AudioManager;
}

/** Player-facing bridge for the FGA-16 adaptive radio model. */
export function AdaptiveRadioControls({ manager }: Props) {
  const model = useRef<AdaptiveRadioModel | null>(null);
  const player = useRef<AdaptiveRadioPlayer | null>(null);
  const [ready, setReady] = useState(true);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("Start the radio when you want music.");
  const [trackTitle, setTrackTitle] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    const unsubscribe = manager.subscribe((event) => {
      if (event.type === "PLAYBACK_START" && event.assetId && model.current) {
        setTrackTitle(model.current.track(event.assetId).title);
        setStatus("Adaptive radio is playing.");
      }
      if (event.type === "PLAYBACK_STOP" && !cancelled) setStatus("Adaptive radio is stopped.");
      if (event.type === "FALLBACK_ACTIVATED" && !cancelled) setStatus("The radio could not start; the visual case remains complete without sound.");
      if (event.type === "PLAYBACK_SUPPRESSED" && !cancelled) setStatus("Adaptive radio is suppressed by the current sensory preference.");
    });
    return () => {
      cancelled = true;
      unsubscribe();
      manager.stopAll();
      model.current = null;
      player.current = null;
    };
  }, [manager]);

  async function toggleRadio() {
    if (busy) return;
    if (trackTitle) {
      manager.stopAll();
      setTrackTitle(null);
      return;
    }
    setBusy(true);
    try {
      if (!player.current) {
        const songs = await loadSongCatalog();
        if (!model.current) model.current = new AdaptiveRadioModel(songs);
        player.current = new AdaptiveRadioPlayer(model.current, manager);
      }
      const outcome = await player.current.start(undefined, true);
      if (outcome !== "PLAYING") setTrackTitle(null);
    } catch {
      setStatus("The radio catalogue is unavailable; the transcript and visual case remain available.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="adaptive-radio" aria-labelledby="adaptive-radio-title">
      <div>
        <p className="eyebrow">FGA-16 radio</p>
        <h2 id="adaptive-radio-title">The case has a radio</h2>
      </div>
      <p>Optional music is selected from the versioned catalogue and changes only between complete tracks. It never changes evidence, scoring or the verdict.</p>
      <button className="button secondary" type="button" disabled={!ready || busy} onClick={() => void toggleRadio()}>
        {busy ? "Starting radio…" : trackTitle ? "Stop adaptive radio" : "Start adaptive radio"}
      </button>
      {trackTitle ? <p className="audio-controls__status" role="status">Now playing: {trackTitle}</p> : null}
      <p className="audio-controls__status" role="status">{status}</p>
    </section>
  );
}
