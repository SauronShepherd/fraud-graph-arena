import { describe, expect, it } from "vitest";
import { AdaptiveRadioModel, AdaptiveRadioPlayer, type SongProfile } from "./adaptiveRadio";

function song(id: string, arousal: number, valence: number, tension: number, focus: number): SongProfile {
  return {
    id,
    title: id,
    source_file: `${id}.mp3`,
    prepared_file: `${id}.mp3`,
    path: `/audio/${id}.mp3`,
    duration_s: 120,
    tempo_bpm: 90,
    features: { arousal, valence, tension, focus },
    attributes: {
      tempo_band: "mid",
      energy_band: "medium",
      valence_band: "neutral",
      tension_band: "watchful",
      focus_band: "steady",
      mode: "major",
      dynamic_band: "moderate",
      texture_band: "balanced",
      role: "transition",
    },
    tags: [],
  };
}

const catalogue = [
  song("calm", 0.15, 0.72, 0.2, 0.85),
  song("bright", 0.55, 0.85, 0.25, 0.65),
  song("panic", 0.9, 0.25, 0.9, 0.2),
  song("noir", 0.45, 0.35, 0.65, 0.45),
];

describe("FGA-16 adaptive radio model", () => {
  it("moves a careful, successful player toward calm and bright music", () => {
    const model = new AdaptiveRadioModel(catalogue, { revisitAfterMs: 1_000 });
    for (let index = 0; index < 12; index += 1) {
      model.observe({
        atMs: index * 8_000,
        decisionLatencyMs: 8_000,
        movementIntensity: 0.15,
        correct: true,
        risk: 0.1,
      });
    }

    expect(model.snapshot.arousal).toBeLessThan(0.4);
    expect(model.snapshot.valence).toBeGreaterThan(0.65);
    expect(model.snapshot.focus).toBeGreaterThan(0.7);
    expect(model.planNext(100_000).track.id).toBe("calm");
  });

  it("moves an accelerated error-prone player toward tense, high-arousal music", () => {
    const model = new AdaptiveRadioModel(catalogue, { revisitAfterMs: 1_000 });
    for (let index = 0; index < 12; index += 1) {
      model.observe({
        atMs: index * 800,
        decisionLatencyMs: 150,
        movementIntensity: 0.95,
        correct: false,
        risk: 0.9,
        reversal: index % 2 === 0,
      });
    }

    expect(model.snapshot.arousal).toBeGreaterThan(0.65);
    expect(model.snapshot.valence).toBeLessThan(0.4);
    expect(model.snapshot.tension).toBeGreaterThan(0.65);
    expect(model.planNext(100_000).track.id).toBe("panic");
  });

  it("never changes a playing track during planning and only advances at the end", () => {
    const model = new AdaptiveRadioModel(catalogue, { revisitAfterMs: 1_000 });
    model.startTrack("bright", 0);
    const plan = model.planNext(10_000);

    expect(model.activeTrackId).toBe("bright");
    expect(() => model.startTrack(plan.track.id, 10_001)).toThrow("AUDIO_TRACK_ALREADY_PLAYING");
    expect(model.finishTrack(120_000).track.id).toBe(plan.track.id);
    expect(model.activeTrackId).toBe(plan.track.id);
  });

  it("does not immediately repeat recent tracks, then allows them after the cooldown", () => {
    const model = new AdaptiveRadioModel(catalogue, { revisitAfterMs: 10_000 });
    model.startTrack("calm", 0);
    const next = model.finishTrack(1_000);
    expect(next.track.id).not.toBe("calm");

    model.finishTrack(2_000);
    const third = model.planNext(3_000);
    expect(third.track.id).not.toBe(model.activeTrackId);

    model.finishTrack(20_000);
    const afterCooldown = model.planNext(21_000);
    expect(["calm", "bright", "panic", "noir"]).toContain(afterCooldown.track.id);
  });

  it("rejects out-of-order telemetry because recency is part of the model", () => {
    const model = new AdaptiveRadioModel(catalogue);
    model.observe({ atMs: 100, decisionLatencyMs: 500, movementIntensity: 0.5, correct: null, risk: 0.5 });
    expect(() => model.observe({ atMs: 99, decisionLatencyMs: 500, movementIntensity: 0.5, correct: null, risk: 0.5 })).toThrow("AUDIO_MOVE_OUT_OF_ORDER");
  });

  it("delegates preferences to AudioManager and advances only from its ended callback", async () => {
    const calls: Array<{ id: string; onEnded?: () => void }> = [];
    const audio = {
      play: async (asset: { id: string }, options: { onEnded?: () => void }) => {
        calls.push({ id: asset.id, onEnded: options.onEnded });
        return "PLAYING" as const;
      },
    };
    let now = 0;
    const model = new AdaptiveRadioModel(catalogue, { revisitAfterMs: 1_000 });
    const player = new AdaptiveRadioPlayer(model, audio, () => now);

    await expect(player.start("bright")).resolves.toBe("PLAYING");
    expect(calls).toHaveLength(1);
    expect(model.activeTrackId).toBe("bright");

    now = 120_000;
    calls[0].onEnded?.();
    await Promise.resolve();
    expect(calls).toHaveLength(2);
    expect(model.activeTrackId).toBe(calls[1].id);
  });
});
