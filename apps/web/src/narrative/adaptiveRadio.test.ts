import { describe, expect, it } from "vitest";
import generatedCatalog from "../../public/audio/song_catalog.json";
import generatedGraph from "../../public/audio/song_graph.json";
import generatedPolicy from "../../public/audio/radio_policy.json";
import { AdaptiveRadioModel, AdaptiveRadioPlayer, buildSongGraph, DEFAULT_RADIO_POLICY, pressureFromCase, targetForPressure, type SongProfile } from "./adaptiveRadio";
import { rankRadioCandidates } from "./radioSelectorCore.js";
import { AUDIO_SOURCES } from "./audioSources";

function song(id: string, tempo: number, energy: number, tension: number, role: "menu" | "case_open" | "case_close" | "radio_gameplay" = "radio_gameplay"): SongProfile {
  return {
    id, title: id, source_file: `${id}.mp3`, prepared_file: `${id}.mp3`, path: `/audio/${id}.mp3`, duration_s: 120, tempo_bpm: tempo * 180,
    features: { arousal: energy, valence: 0.5, tension, focus: 0.5 },
    target: { tempo, energy, tension },
    attributes: { tempo_band: "mid", energy_band: "medium", valence_band: "neutral", tension_band: "watchful", focus_band: "steady", mode: "major", dynamic_band: "moderate", texture_band: "balanced", role },
    tags: [], role,
  };
}

const catalogue = [
  song("menu", 0.2, 0.2, 0.2, "menu"),
  song("slow", 0.2, 0.2, 0.2),
  song("steady", 0.5, 0.5, 0.5),
  song("urgent", 0.9, 0.9, 0.9),
  song("bright", 0.8, 0.8, 0.35),
];

describe("FGA pressure-aware radio model", () => {
  it("calculates bounded pressure from the maximum exhausted resource", () => {
    expect(pressureFromCase({ coinsLeft: 10, coinsStart: 10, timeLeftSeconds: 1200, timeStartSeconds: 1200 }).pressure).toBe(0);
    expect(pressureFromCase({ coinsLeft: 0, coinsStart: 10, timeLeftSeconds: 1200, timeStartSeconds: 1200 }).pressure).toBe(1);
    expect(pressureFromCase({ coinsLeft: 8, coinsStart: 10, timeLeftSeconds: 300, timeStartSeconds: 1200 }).pressure).toBe(0.75);
    expect(pressureFromCase({ coinsLeft: 0, coinsStart: 0, timeLeftSeconds: 0, timeStartSeconds: 0 }).pressure).toBe(1);
  });

  it("raises every target speed dimension monotonically with pressure", () => {
    const low = targetForPressure(0);
    const high = targetForPressure(1);
    expect(high.tempo).toBeGreaterThan(low.tempo);
    expect(high.energy).toBeGreaterThan(low.energy);
    expect(high.tension).toBeGreaterThan(low.tension);
  });

  it("keeps the expected selected tempo strongly aligned with a pressure ramp", () => {
    const catalog = generatedCatalog as unknown as { songs: SongProfile[] };
    const graph = generatedGraph as unknown as Parameters<typeof rankRadioCandidates>[0]["graph"];
    const policy = generatedPolicy as unknown as typeof DEFAULT_RADIO_POLICY;
    const pressures = Array.from({ length: 60 }, (_, index) => 0.05 + (0.9 * index) / 59);
    const expectedTempos = pressures.map((pressure) => {
      const target = targetForPressure(pressure, policy);
      const distribution = rankRadioCandidates({ songs: catalog.songs, graph, policy, currentTrackId: null, target, lastPlayedAt: new Map(), stationChanges: new Map(), atMs: 0, explorationEnabled: true, graphEnabled: true });
      return distribution.reduce((sum, item) => sum + item.probability * Math.min(1, Math.max(0, (item.track.tempo_bpm - 80) / 80)), 0);
    });
    const mean = (values: number[]) => values.reduce((sum, value) => sum + value, 0) / values.length;
    const meanPressure = mean(pressures);
    const meanTempo = mean(expectedTempos);
    const correlation = pressures.reduce((sum, pressure, index) => sum + (pressure - meanPressure) * (expectedTempos[index] - meanTempo), 0)
      / Math.sqrt(pressures.reduce((sum, pressure) => sum + (pressure - meanPressure) ** 2, 0) * expectedTempos.reduce((sum, tempo) => sum + (tempo - meanTempo) ** 2, 0));
    expect(correlation).toBeGreaterThanOrEqual(0.5);
  });

  it("uses graph affinity without hard-blocking pressure-fit songs", () => {
    const graph = buildSongGraph(catalogue, 2);
    const model = new AdaptiveRadioModel(catalogue, { graph, random: () => 0, graphEnabled: true });
    model.startTrack("slow", 0);
    const plan = model.planNext(1, { coinsLeft: 0, coinsStart: 10, timeLeftSeconds: 0, timeStartSeconds: 1200 });
    expect(plan.explanation.factors.map((factor) => factor.factor)).toEqual(["target_fit", "graph_affinity", "novelty", "role_weight", "exploration", "personal_preference"]);
    expect(plan.explanation.factors.find((factor) => factor.factor === "graph_affinity")?.value).toBeGreaterThan(0);
    expect(plan.explanation.factors.reduce((sum, factor) => sum + factor.contribution, 0)).toBeCloseTo(plan.score, 5);
    expect(plan.explanation.distribution).toHaveLength(4);
  });

  it("is reproducible for the same seed and state", () => {
    const graph = buildSongGraph(catalogue, 3);
    const input = { coinsLeft: 4, coinsStart: 10, timeLeftSeconds: 600, timeStartSeconds: 1200 };
    const first = new AdaptiveRadioModel(catalogue, { graph, random: () => 0.37 });
    const second = new AdaptiveRadioModel(catalogue, { graph, random: () => 0.37 });
    first.startTrack("steady", 0); second.startTrack("steady", 0);
    expect(first.planNext(1000, input).track.id).toBe(second.planNext(1000, input).track.id);
  });

  it("keeps probabilities positive, sums them and respects cooldown without immediate repeats", () => {
    const model = new AdaptiveRadioModel(catalogue, { random: () => 0 });
    model.startTrack("steady", 0);
    const first = model.finishTrack(1000);
    expect(first.track.id).not.toBe("steady");
    expect(first.probability).toBeGreaterThan(0);
    const second = model.planNext(2000);
    expect(second.track.id).not.toBe(model.activeTrackId);
    expect(second.probability).toBeGreaterThan(0);
    expect(second.explanation.distribution.reduce((sum, item) => sum + item.probability, 0)).toBeCloseTo(1, 5);
  });

  it("keeps menu 00 available with a lower role weight and excludes other roles", () => {
    const model = new AdaptiveRadioModel([...catalogue, { ...song("other", 0.5, 0.5, 0.5), role: "other" }], { random: () => 0 });
    expect(model.policyConfig.role_weights.menu).toBeGreaterThan(0);
    expect(model.policyConfig.role_weights.menu).toBeLessThan(model.policyConfig.role_weights.radio_gameplay);
    model.startTrack("slow", 0);
    const plan = model.planNext(1);
    expect(plan.track.id).not.toBe("other");
  });

  it("keeps narrative cues available at lower gameplay weights", () => {
    expect(DEFAULT_RADIO_POLICY.role_weights.case_open).toBeGreaterThan(0);
    expect(DEFAULT_RADIO_POLICY.role_weights.case_close).toBeGreaterThan(0);
    expect(DEFAULT_RADIO_POLICY.role_weights.case_open).toBeLessThan(DEFAULT_RADIO_POLICY.role_weights.radio_gameplay);
    expect(DEFAULT_RADIO_POLICY.role_weights.case_close).toBeLessThan(DEFAULT_RADIO_POLICY.role_weights.radio_gameplay);
    const graph = buildSongGraph([
      song("menu", 0.2, 0.2, 0.2, "menu"),
      song("open", 0.2, 0.2, 0.2, "case_open"),
      song("close", 0.8, 0.8, 0.2, "case_close"),
      song("game", 0.5, 0.5, 0.5),
    ], 2);
    expect(graph.nodes.map((node) => node.role)).toEqual(expect.arrayContaining(["menu", "case_open", "case_close", "radio_gameplay"]));
  });

  it("advances only from ended and never changes the active track during planning", async () => {
    const calls: Array<{ id: string; onEnded?: () => void }> = [];
    const audio = { play: async (asset: { id: string }, options: { onEnded?: () => void }) => { calls.push({ id: asset.id, onEnded: options.onEnded }); return "PLAYING" as const; } };
    let now = 0;
    const model = new AdaptiveRadioModel(catalogue, { random: () => 0 });
    const player = new AdaptiveRadioPlayer(model, audio, () => now);
    await expect(player.start("slow")).resolves.toBe("PLAYING");
    expect(model.activeTrackId).toBe("slow");
    model.planNext(1000);
    expect(model.activeTrackId).toBe("slow");
    now = 120_000;
    calls[0].onEnded?.();
    await Promise.resolve();
    expect(calls).toHaveLength(2);
    expect(model.activeTrackId).toBe(calls[1].id);
  });

  it("queues a station advance without changing the current track and learns a gentle preference signal", () => {
    const model = new AdaptiveRadioModel(catalogue, { random: () => 0, graphEnabled: false, policy: { ...DEFAULT_RADIO_POLICY, cooldown_ms: 0 } });
    model.startTrack("slow", 0);
    const next = model.changeStation(1000);
    expect(next.track.id).not.toBe("slow");
    expect(model.activeTrackId).toBe("slow");
    expect(model.stationChangeCounts.get("slow")).toBe(1);
    model.changeStation(1100);
    expect(model.stationChangeCounts.get("slow")).toBe(2);
    const graph = buildSongGraph(catalogue, 2);
    const base = rankRadioCandidates({ songs: catalogue, graph, policy: model.policyConfig, currentTrackId: "steady", target: targetForPressure(0), graphEnabled: false });
    const disliked = rankRadioCandidates({ songs: catalogue, graph, policy: model.policyConfig, currentTrackId: "steady", target: targetForPressure(0), graphEnabled: false, stationChanges: new Map([["slow", 2]]) });
    expect(disliked.find((item) => item.track.id === "slow")?.probability).toBeLessThan(base.find((item) => item.track.id === "slow")?.probability ?? 1);
    model.finishTrack(120_000);
  });

  it("decays station-change preference strictly without making a track impossible", () => {
    const graph = buildSongGraph(catalogue, 2);
    const probabilities = [1, 2, 3, 5, 10].map((changes) => rankRadioCandidates({
      songs: catalogue,
      graph,
      policy: DEFAULT_RADIO_POLICY,
      currentTrackId: "steady",
      target: targetForPressure(0),
      graphEnabled: false,
      stationChanges: new Map([["slow", changes]]),
    }).find((item) => item.track.id === "slow")?.probability ?? 0);
    expect(probabilities.every((value) => value > 0)).toBe(true);
    expect(probabilities).toEqual([...probabilities].sort((a, b) => b - a));
    expect(new Set(probabilities).size).toBe(probabilities.length);
  });

  it("keeps the checked-in policy and role sources synchronized", () => {
    const generated = generatedPolicy;
    const catalog = generatedCatalog as unknown as { songs: SongProfile[] };
    expect(DEFAULT_RADIO_POLICY).toEqual(generated);
    const rolePaths = Object.fromEntries(catalog.songs.filter((song) => ["menu", "case_open", "case_close"].includes(song.role ?? ""))
      .map((song) => [song.role, song.path]));
    expect(AUDIO_SOURCES["menu-selection"]).toBe(rolePaths.menu);
    expect(AUDIO_SOURCES["radio-case-open"]).toBe(rolePaths.case_open);
    expect(AUDIO_SOURCES["radio-case-close"]).toBe(rolePaths.case_close);
  });
});
