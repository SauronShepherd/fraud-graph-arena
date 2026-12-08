import { useEffect, useRef, useState } from "react";
import { AdaptiveRadioModel, AdaptiveRadioPlayer, loadRadioPolicy, loadSongCatalog, loadSongGraph, pressureFromCase, type CasePressureInput } from "../narrative/adaptiveRadio";
import { AudioManager } from "../narrative/audio";

interface Props {
  manager: AudioManager;
  pressure: CasePressureInput;
}

function audioOutcomeMessage(outcome: "FALLBACK" | "SUPPRESSED"): string {
  return outcome === "SUPPRESSED"
    ? "Audio blocked by the current playback policy"
    : "Fallback audio is unavailable";
}

export function BoardRadio({ manager, pressure }: Props) {
  const [on, setOn] = useState(false);
  const [busy, setBusy] = useState(false);
  const [trackTitle, setTrackTitle] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [catalogUnavailable, setCatalogUnavailable] = useState(false);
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
    const [songsResult, graphResult, policyResult] = await Promise.allSettled([loadSongCatalog(), loadSongGraph(), loadRadioPolicy()]);
    if (songsResult.status === "rejected") throw new Error("RADIO_CATALOG_UNAVAILABLE");
    if (graphResult.status === "rejected") throw new Error("RADIO_GRAPH_UNAVAILABLE");
    if (policyResult.status === "rejected") throw new Error("RADIO_POLICY_UNAVAILABLE");
    const songs = songsResult.value;
    const graph = graphResult.value;
    const policy = policyResult.value;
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
      setNotice(null);
      setCatalogUnavailable(false);
      setOn(false);
      return;
    }
    setBusy(true);
    setError(null);
    setNotice(null);
    setCatalogUnavailable(false);
    try {
      const radio = await ensurePlayer();
      const outcome = await radio.start(undefined, true);
      if (outcome === "PLAYING") setOn(true);
      else setError(audioOutcomeMessage(outcome));
    } catch (caught) {
      setCatalogUnavailable(true);
      setError(caught instanceof Error && caught.message === "RADIO_GRAPH_UNAVAILABLE"
        ? "Radio relationship graph unavailable"
        : caught instanceof Error && caught.message === "RADIO_POLICY_UNAVAILABLE"
          ? "Radio policy unavailable"
          : "Radio catalogue unavailable");
    } finally {
      setBusy(false);
    }
  }

  async function nextStation() {
    if (!player.current || busy) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      model.current?.setCasePressure(pressure);
      const outcome = await player.current.changeStation(true);
      if (outcome === "QUEUED") setNotice("Next song queued for the end of this track");
      else if (outcome !== "PLAYING") setError("The next track is not available");
    } catch {
      setError("The next track could not start");
    } finally {
      setBusy(false);
    }
  }

  const radioState = catalogUnavailable ? "catalog-unavailable" : error ? "error" : busy ? (on ? "tuning" : "powering") : notice ? "queued" : on ? "on" : "off";
  const statusLabel = radioState === "powering" ? "POWERING UP" : radioState === "tuning" ? "CHANGING STATION" : radioState === "error" ? "NO AUDIO" : radioState === "catalog-unavailable" ? "CATALOGUE OFFLINE" : radioState === "queued" ? "TRACK QUEUED" : on ? "TUNED" : "STANDBY";

  return <section className={`board-radio board-radio--${radioState}${on ? " board-radio--on" : ""}`} aria-label="Desk radio" data-radio-state={radioState}>
    <div className="board-radio__topline"><span>FIELD RECEIVER</span><i className="board-radio__pilot" aria-hidden="true" /> <small>{statusLabel}</small></div>
    <div className="board-radio__speaker" aria-hidden="true"><span /><span /><span /><span /><span /><span /><span /><span /></div>
    <div className="board-radio__tuning" aria-hidden="true"><span>AM</span><b>540</b><i /><b>1600</b><span>kHz</span></div>
    <div className="board-radio__dial" aria-hidden="true"><i /></div>
    <div className="board-radio__knob" aria-hidden="true"><i /></div>
    <div className="board-radio__label"><small>PROGRAM · {Math.round(pressureView.pressure * 100)}% SIGNAL PRESSURE</small><strong>{busy ? (on ? "CHANGING STATION…" : "POWERING UP…") : on ? trackTitle ?? "TUNING…" : catalogUnavailable ? "CATALOGUE OFFLINE" : error ? "NO AUDIO" : "RADIO OFF"}</strong>{error ? <em className={`board-radio__message board-radio__message--error${catalogUnavailable ? " board-radio__message--catalog" : ""}`}>{error}</em> : notice ? <em className="board-radio__message">{notice}</em> : null}</div>
    <div className="board-radio__controls">
      <button type="button" className="board-radio__control board-radio__control--power" aria-pressed={on} aria-label={on ? "Turn radio off" : "Turn radio on"} disabled={busy} onClick={() => void togglePower()}><span aria-hidden="true">⏻</span></button>
      <button type="button" className="board-radio__control board-radio__control--station" aria-label="Change radio station" title="Change radio station" disabled={!on || busy} onClick={() => void nextStation()}><span aria-hidden="true">◀▶</span></button>
    </div>
  </section>;
}
