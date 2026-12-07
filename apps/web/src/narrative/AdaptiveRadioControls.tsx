import { useEffect, useRef, useState } from "react";
import { AdaptiveRadioModel, AdaptiveRadioPlayer, loadRadioPolicy, loadSongCatalog, loadSongGraph } from "./adaptiveRadio";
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
        const [graph, policy] = await Promise.all([loadSongGraph(), loadRadioPolicy()]);
        if (!model.current) model.current = new AdaptiveRadioModel(songs, { graph, policy, random: Math.random });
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

  async function changeStation() {
    if (busy || !player.current) return;
    setBusy(true);
    try {
      const outcome = await player.current.changeStation(true);
      if (outcome === "QUEUED") setStatus("The next pressure-aware track is queued for the end of the current song.");
    } catch {
      setStatus("The station could not change yet; the current case remains available.");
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
      <p>Optional music follows only the case pressure from coins and time. The graph and declared pressure curve influence the next track; it never changes evidence, scoring or the verdict.</p>
      <button className="button secondary" type="button" disabled={!ready || busy} onClick={() => void toggleRadio()}>
        {busy ? "Starting radio…" : trackTitle ? "Stop adaptive radio" : "Start adaptive radio"}
      </button>
      {trackTitle ? <button className="button secondary" type="button" disabled={busy} onClick={() => void changeStation()}>Change station</button> : null}
      {trackTitle ? <p className="audio-controls__status" role="status">Now playing: {trackTitle}</p> : null}
      <p className="audio-controls__status" role="status">{status}</p>
    </section>
  );
}
