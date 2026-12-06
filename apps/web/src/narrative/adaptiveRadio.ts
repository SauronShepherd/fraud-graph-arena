export interface MusicVector {
  arousal: number;
  valence: number;
  tension: number;
  focus: number;
}

export interface SongAttributes {
  tempo_band: string;
  energy_band: string;
  valence_band: string;
  tension_band: string;
  focus_band: string;
  mode: string;
  dynamic_band: string;
  texture_band: string;
  role: string;
}

export interface SongProfile {
  id: string;
  title: string;
  source_file: string;
  source_sha256?: string;
  prepared_file: string;
  path: string;
  duration_s: number;
  tempo_bpm: number;
  features: MusicVector;
  attributes: SongAttributes;
  tags: string[];
  analysis_confidence?: number;
}

export interface SongCatalogDocument {
  schema_version: string;
  analysis: {
    method: string;
    source_count: number;
    semantic_warning: string;
    classifier_version?: string;
    sample_window_s?: number;
    normalization?: string;
    source_directory?: string;
    scientific_basis?: string[];
  };
  songs: SongProfile[];
}

export interface PlayerMove {
  atMs: number;
  decisionLatencyMs: number;
  movementIntensity: number;
  correct: boolean | null;
  risk: number;
  reversal?: boolean;
}

export interface PlayerSnapshot extends MusicVector {
  confidence: number;
  samples: number;
}

export interface PlannedTrack {
  track: SongProfile;
  score: number;
  target: PlayerSnapshot;
  cooldownRelaxed: boolean;
}

export interface AdaptiveRadioOptions {
  revisitAfterMs?: number;
  smoothing?: number;
}

export const SONG_CATALOG_URL = "/audio/song_profiles.json";

const SONG_CATALOG_SCHEMA = "fga16-radio-song-profile-v2";
const SONG_ATTRIBUTE_KEYS: Array<keyof SongAttributes> = [
  "tempo_band",
  "energy_band",
  "valence_band",
  "tension_band",
  "focus_band",
  "mode",
  "dynamic_band",
  "texture_band",
  "role",
];

const DEFAULT_REVISIT_AFTER_MS = 10 * 60 * 1000;
const FEATURE_WEIGHTS: MusicVector = {
  arousal: 0.35,
  valence: 0.25,
  tension: 0.25,
  focus: 0.15,
};

function clamp(value: number, lower = 0, upper = 1): number {
  return Math.min(upper, Math.max(lower, Number.isFinite(value) ? value : lower));
}

function copySnapshot(snapshot: PlayerSnapshot): PlayerSnapshot {
  return { ...snapshot };
}

function featureDistance(left: MusicVector, right: MusicVector): number {
  return (
    Math.abs(left.arousal - right.arousal) * FEATURE_WEIGHTS.arousal
    + Math.abs(left.valence - right.valence) * FEATURE_WEIGHTS.valence
    + Math.abs(left.tension - right.tension) * FEATURE_WEIGHTS.tension
    + Math.abs(left.focus - right.focus) * FEATURE_WEIGHTS.focus
  );
}

function isMusicVector(value: unknown): value is MusicVector {
  if (!value || typeof value !== "object") return false;
  const vector = value as Record<string, unknown>;
  return ["arousal", "valence", "tension", "focus"].every((key) => {
    const candidate = vector[key];
    return typeof candidate === "number" && Number.isFinite(candidate) && candidate >= 0 && candidate <= 1;
  });
}

function isSongAttributes(value: unknown): value is SongAttributes {
  if (!value || typeof value !== "object") return false;
  const attributes = value as Record<string, unknown>;
  return SONG_ATTRIBUTE_KEYS.every((key) => typeof attributes[key] === "string" && attributes[key].length > 0);
}

export function validateSongCatalog(value: unknown): SongCatalogDocument {
  if (!value || typeof value !== "object") throw new Error("AUDIO_CATALOG_INVALID");
  const document = value as Partial<SongCatalogDocument>;
  if (document.schema_version !== SONG_CATALOG_SCHEMA || !Array.isArray(document.songs)) {
    throw new Error("AUDIO_CATALOG_INVALID");
  }
  const ids = new Set<string>();
  const songs = document.songs.map((song) => {
    if (!song || typeof song !== "object") throw new Error("AUDIO_CATALOG_INVALID_SONG");
    const candidate = song as SongProfile;
    if (
      !candidate.id || ids.has(candidate.id) || !candidate.path || !candidate.source_file
      || !candidate.prepared_file || !candidate.title || !isSongAttributes(candidate.attributes)
      || !Number.isFinite(candidate.duration_s) || candidate.duration_s <= 0
      || !Number.isFinite(candidate.tempo_bpm) || candidate.tempo_bpm <= 0
      || !isMusicVector(candidate.features)
      || !Array.isArray(candidate.tags)
    ) {
      throw new Error(`AUDIO_CATALOG_INVALID_SONG:${candidate.id ?? "unknown"}`);
    }
    ids.add(candidate.id);
    return {
      ...candidate,
      features: { ...candidate.features },
      attributes: { ...candidate.attributes },
      tags: [...candidate.tags],
    };
  });
  return {
    schema_version: document.schema_version,
    analysis: document.analysis ?? { method: "unknown", source_count: songs.length, semantic_warning: "" },
    songs,
  };
}

export async function loadSongCatalog(
  fetcher: typeof fetch = fetch,
  url = SONG_CATALOG_URL,
): Promise<SongProfile[]> {
  const response = await fetcher(url);
  if (!response.ok) throw new Error(`AUDIO_CATALOG_UNAVAILABLE:${response.status}`);
  return validateSongCatalog(await response.json()).songs;
}

/**
 * Interpretable online music model. It estimates a current play state from
 * telemetry and chooses a complete next track. It never switches the active
 * track: only finishTrack() is allowed to advance playback.
 */
export class AdaptiveRadioModel {
  private readonly songsById: ReadonlyMap<string, SongProfile>;
  private readonly revisitAfterMs: number;
  private readonly smoothing: number;
  private readonly lastPlayedAt = new Map<string, number>();
  private snapshotValue: PlayerSnapshot = {
    arousal: 0.5,
    valence: 0.5,
    tension: 0.5,
    focus: 0.5,
    confidence: 0,
    samples: 0,
  };
  private currentTrackId: string | null = null;
  private currentStartedAtMs: number | null = null;
  private plannedValue: PlannedTrack | null = null;
  private lastMoveAtMs: number | null = null;

  constructor(songs: readonly SongProfile[], options: AdaptiveRadioOptions = {}) {
    const catalog = validateSongCatalog({
      schema_version: SONG_CATALOG_SCHEMA,
      analysis: { method: "runtime catalog", source_count: songs.length, semantic_warning: "" },
      songs,
    }).songs;
    if (catalog.length === 0) throw new Error("AUDIO_CATALOG_EMPTY");
    this.songsById = new Map(catalog.map((song) => [song.id, song]));
    this.revisitAfterMs = Math.max(0, options.revisitAfterMs ?? DEFAULT_REVISIT_AFTER_MS);
    this.smoothing = clamp(options.smoothing ?? 0.25, 0.01, 1);
  }

  get snapshot(): PlayerSnapshot {
    return copySnapshot(this.snapshotValue);
  }

  get activeTrackId(): string | null {
    return this.currentTrackId;
  }

  track(trackId: string): SongProfile {
    const value = this.songsById.get(trackId);
    if (!value) throw new Error(`AUDIO_TRACK_UNKNOWN:${trackId}`);
    return value;
  }

  observe(move: PlayerMove): PlayerSnapshot {
    if (!Number.isFinite(move.atMs) || move.atMs < 0) throw new Error("AUDIO_MOVE_INVALID_TIME");
    if (this.lastMoveAtMs !== null && move.atMs < this.lastMoveAtMs) throw new Error("AUDIO_MOVE_OUT_OF_ORDER");
    if (!Number.isFinite(move.decisionLatencyMs) || move.decisionLatencyMs < 0) throw new Error("AUDIO_MOVE_INVALID_LATENCY");
    const movement = clamp(move.movementIntensity);
    const risk = clamp(move.risk);
    const correctness = move.correct === null ? 0.5 : move.correct ? 1 : 0;
    const speed = clamp(1 - move.decisionLatencyMs / 12_000);
    const reversal = move.reversal ? 1 : 0;
    const observation: MusicVector = {
      arousal: clamp(0.45 * movement + 0.35 * speed + 0.2 * (1 - correctness)),
      valence: clamp(0.25 + 0.5 * correctness),
      tension: clamp(0.45 * (1 - correctness) + 0.25 * risk + 0.2 * reversal + 0.1 * speed),
      focus: clamp(0.55 * correctness + 0.25 * (1 - risk) + 0.2 * (1 - reversal)),
    };
    this.snapshotValue = {
      arousal: this.ema(this.snapshotValue.arousal, observation.arousal),
      valence: this.ema(this.snapshotValue.valence, observation.valence),
      tension: this.ema(this.snapshotValue.tension, observation.tension),
      focus: this.ema(this.snapshotValue.focus, observation.focus),
      samples: this.snapshotValue.samples + 1,
      confidence: clamp((this.snapshotValue.samples + 1) / 8),
    };
    this.lastMoveAtMs = move.atMs;
    if (this.currentTrackId !== null) this.planNext(move.atMs);
    return this.snapshot;
  }

  startTrack(trackId: string, atMs: number): void {
    if (this.currentTrackId !== null) throw new Error("AUDIO_TRACK_ALREADY_PLAYING");
    const track = this.songsById.get(trackId);
    if (!track) throw new Error(`AUDIO_TRACK_UNKNOWN:${trackId}`);
    this.currentTrackId = trackId;
    this.currentStartedAtMs = atMs;
    this.lastPlayedAt.set(trackId, atMs);
    this.plannedValue = null;
  }

  planNext(atMs: number): PlannedTrack {
    if (!Number.isFinite(atMs) || atMs < 0) throw new Error("AUDIO_PLAN_INVALID_TIME");
    const candidates = this.availableCandidates(atMs);
    const ranked = candidates.songs
      .map((track) => ({
        track,
        score: this.score(track, atMs),
      }))
      .sort((left, right) => right.score - left.score || left.track.id.localeCompare(right.track.id));
    const best = ranked[0];
    if (!best) throw new Error("AUDIO_NO_NEXT_TRACK");
    this.plannedValue = {
      track: best.track,
      score: Number(best.score.toFixed(6)),
      target: this.snapshot,
      cooldownRelaxed: candidates.cooldownRelaxed,
    };
    return this.plannedValue;
  }

  finishTrack(atMs: number): PlannedTrack {
    if (this.currentTrackId === null || this.currentStartedAtMs === null) throw new Error("AUDIO_NO_ACTIVE_TRACK");
    if (atMs < this.currentStartedAtMs) throw new Error("AUDIO_TRACK_FINISHED_TOO_EARLY");
    const plan = this.plannedValue ?? this.planNext(atMs);
    const track = plan.track;
    this.currentTrackId = track.id;
    this.currentStartedAtMs = atMs;
    this.lastPlayedAt.set(track.id, atMs);
    this.plannedValue = null;
    return plan;
  }

  private ema(previous: number, next: number): number {
    return clamp(previous + this.smoothing * (next - previous));
  }

  private availableCandidates(atMs: number): { songs: SongProfile[]; cooldownRelaxed: boolean } {
    const withoutCurrent = this.catalog().filter((song) => song.id !== this.currentTrackId);
    const eligible = withoutCurrent.filter((song) => {
      const lastPlayed = this.lastPlayedAt.get(song.id);
      return lastPlayed === undefined || atMs - lastPlayed >= this.revisitAfterMs;
    });
    if (eligible.length > 0) return { songs: eligible, cooldownRelaxed: false };
    if (withoutCurrent.length > 0) return { songs: withoutCurrent, cooldownRelaxed: true };
    return { songs: this.catalog(), cooldownRelaxed: true };
  }

  private score(track: SongProfile, atMs: number): number {
    const similarity = 1 - featureDistance(track.features, this.snapshotValue);
    const lastPlayed = this.lastPlayedAt.get(track.id);
    const novelty = lastPlayed === undefined ? 0.04 : clamp((atMs - lastPlayed) / Math.max(this.revisitAfterMs, 1)) * 0.02;
    return similarity + novelty;
  }

  private catalog(): SongProfile[] {
    return [...this.songsById.values()];
  }
}
import type { AudioManager } from "./audio";


/**
 * Thin browser adapter. AudioManager owns preference, mute and fallback policy;
 * this adapter owns only the model's "wait for ended, then advance" contract.
 */
export class AdaptiveRadioPlayer {
  constructor(
    private readonly model: AdaptiveRadioModel,
    private readonly audio: Pick<AudioManager, "play">,
    private readonly clock: () => number = () => Date.now(),
  ) {}

  observe(move: PlayerMove): PlayerSnapshot {
    return this.model.observe(move);
  }

  async start(initialTrackId?: string, userInitiated = true): Promise<"PLAYING" | "FALLBACK" | "SUPPRESSED"> {
    const now = this.clock();
    const first = initialTrackId ? this.model.track(initialTrackId) : this.model.planNext(now).track;
    this.model.startTrack(first.id, now);
    return this.play(first, userInitiated);
  }

  private play(track: SongProfile, userInitiated: boolean): Promise<"PLAYING" | "FALLBACK" | "SUPPRESSED"> {
    return this.audio.play(
      { id: track.id, src: track.path, bus: "music" },
      {
        userInitiated,
        onEnded: () => {
          const next = this.model.finishTrack(this.clock());
          void this.play(next.track, true);
        },
      },
    );
  }
}
