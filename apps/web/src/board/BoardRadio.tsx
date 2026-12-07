import { useEffect, useRef, useState } from "react";
import { AdaptiveRadioModel, AdaptiveRadioPlayer, loadRadioPolicy, loadSongCatalog, loadSongGraph, pressureFromCase, type CasePressureInput } from "../narrative/adaptiveRadio";
import { AudioManager } from "../narrative/audio";

interface Props {
  manager: AudioManager;
  pressure: CasePressureInput;
}

export function BoardRadio({ manager, pressure }: Props) {
  const [on, setOn] = useState(false);
  const [busy, setBusy] = useState(false);
  const [trackTitle, setTrackTitle] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const model = useRef<AdaptiveRadioModel | null>(null);
  const player = useRef<AdaptiveRadioPlayer | null>(null);
  const pressureView = pressureFromCase(pressure);

  useEffect(() => manager.subscribe((event) => {
    if (event.type === "PLAYBACK_START" && event.assetId && model.current) setTrackTitle(model.current.track(event.assetId).title);
  }), [manager]);

  useEffect(() => {
    model.current?.setCasePressure(pressure);
  }, [pressure.coinsLeft, pressure.coinsStart, pressure.timeLeftSeconds, pressure.timeStartSeconds]);

  useEffect(() => () => {
    manager.stopAll();
    model.current = null;
    player.current = null;
  }, [manager]);

  async function ensurePlayer() {
    if (player.current) return player.current;
    const [songs, graph, policy] = await Promise.all([loadSongCatalog(), loadSongGraph(), loadRadioPolicy()]);
    model.current = new AdaptiveRadioModel(songs, { graph, policy, random: Math.random });
    model.current.setCasePressure(pressure);
    player.current = new AdaptiveRadioPlayer(model.current, manager);
    return player.current;
  }

  async function togglePower() {
    if (busy) return;
    if (on) {
      manager.stopAll();
      model.current = null;
      player.current = null;
      setTrackTitle(null);
      setOn(false);
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const radio = await ensurePlayer();
      const outcome = await radio.start(undefined, true);
      if (outcome === "PLAYING") setOn(true);
      else setError("Audio unavailable");
    } catch {
      setError("Radio catalogue unavailable");
    } finally {
      setBusy(false);
    }
  }

  async function nextStation() {
    if (!player.current || busy) return;
    setBusy(true);
    try {
      model.current?.setCasePressure(pressure);
      const outcome = await player.current.changeStation(true);
      setError(outcome === "QUEUED" ? "Next song queued for the end of this track" : "Audio unavailable");
    } catch {
      setError("The next track could not start");
    } finally {
      setBusy(false);
    }
  }

  return <section className={`board-radio${on ? " board-radio--on" : ""}`} aria-label="Case pressure radio">
    <div className="board-radio__speaker" aria-hidden="true"><span /><span /><span /><span /><span /><span /></div>
    <div className="board-radio__dial" aria-hidden="true"><i /></div>
    <div className="board-radio__label"><small>RADIO · {Math.round(pressureView.pressure * 100)}% PRESSURE</small><strong>{on ? trackTitle ?? "LOADING" : "OFF"}</strong>{error ? <em>{error}</em> : null}</div>
    <div className="board-radio__controls">
      <button type="button" className="board-radio__control board-radio__control--power" aria-pressed={on} aria-label={on ? "Turn radio off" : "Turn radio on"} disabled={busy} onClick={() => void togglePower()}><span aria-hidden="true">⏻</span></button>
      <button type="button" className="board-radio__control board-radio__control--station" aria-label="Choose next pressure-aware song" title="Choose next pressure-aware song" disabled={!on || busy} onClick={() => void nextStation()}><span aria-hidden="true">◀▶</span></button>
    </div>
  </section>;
}
