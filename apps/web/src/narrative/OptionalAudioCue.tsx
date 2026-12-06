import { useEffect, useState } from "react";
import { legacyAudioSource } from "./legacyAssets";
import type { AudioManager } from "./audio";

interface Props {
  assetIds?: string[];
  manager: AudioManager;
}

export function OptionalAudioCue({ assetIds, manager }: Props) {
  const available = (assetIds ?? [])
    .map((id) => ({ id, src: legacyAudioSource(id) }))
    .filter((asset): asset is { id: string; src: string } => Boolean(asset.src));
  const [status, setStatus] = useState<string | null>(null);

  useEffect(() => () => manager.stopAll(), [manager]);

  if (available.length === 0) return null;
  const asset = available[0];

  async function play() {
    const outcome = await manager.play({ id: asset.id, src: asset.src, bus: "music" }, { userInitiated: true });
    setStatus(outcome === "PLAYING" ? "Optional audio is playing." : outcome === "SUPPRESSED" ? "Optional audio is suppressed." : "The transcript remains available without audio.");
  }

  return (
    <section className="optional-audio-cue" data-audio-assets={available.map((item) => item.id).join(",")} aria-labelledby="optional-audio-title">
      <div>
        <p className="eyebrow">Legacy audio layer</p>
        <h2 id="optional-audio-title">Listen if you want to</h2>
      </div>
      <p>The case remains complete without sound. This historical track is optional and starts only after an explicit action.</p>
      <button className="button secondary" type="button" onClick={() => void play()}>Play optional soundtrack</button>
      <audio data-audio-asset={asset.id} preload="none" src={asset.src} aria-label={`Optional soundtrack ${asset.id}`} />
      {status ? <p className="audio-controls__status" role="status">{status}</p> : null}
    </section>
  );
}
