import type { AudioManager } from "./audio";
import { rankRadioCandidates } from "./radioSelectorCore.js";

export interface MusicVector { arousal: number; valence: number; tension: number; focus: number; }
export interface TargetVector { tempo: number; energy: number; tension: number; }
export type SongRole = "menu" | "case_open" | "case_close" | "radio_gameplay" | "other";
export interface SongAttributes { tempo_band: string; energy_band: string; valence_band: string; tension_band: string; focus_band: string; mode: string; dynamic_band: string; texture_band: string; role: string; }
export interface SongProfile {
  id: string; title: string; source_file: string; source_sha256?: string; prepared_file: string; path: string; duration_s: number; tempo_bpm: number;
  features: MusicVector; attributes: SongAttributes; tags: string[]; role?: SongRole; memberships?: Record<string, number>; instrument_memberships?: Record<string, number | null>; vector?: number[]; target?: TargetVector; analysis_confidence?: number;
}
export interface SongCatalogDocument { schema_version: string; analysis: { method: string; source_count: number; semantic_warning: string; classifier_version?: string; sample_window_s?: number; normalization?: string; source_directory?: string; prepared_directory?: string; catalog_version?: string; scientific_basis?: string[] }; songs: SongProfile[]; }
export interface SongGraphNode { id: string; title: string; role: SongRole; memberships: Record<string, number>; vector: number[]; }
export interface SongGraphEdge { source: string; target: string; weight: number; }
export interface SongGraphDocument { schema_version: string; source_tags_schema?: string; k: number; graph_weights?: { music: number; instruments: number }; nodes: SongGraphNode[]; edges: SongGraphEdge[]; }
export interface CasePressureInput { coinsLeft: number; coinsStart: number; timeLeftSeconds: number; timeStartSeconds: number; }
export interface CasePressure { coinsLeft: number; coinsStart: number; timeLeftSeconds: number; timeStartSeconds: number; pressure: number; }
export interface PressureCurve { tempo: { start: number; end: number }; energy: { start: number; end: number }; tension: { start: number; end: number }; }
export interface RadioPolicyConfig { schema_version: string; graph_k: number; cooldown_ms: number; recent_limit: number; temperature: number; exploration: number; role_weights: Record<SongRole, number>; factor_weights: { target_fit: number; graph_affinity: number; novelty: number; role_weight: number; exploration: number; personal_preference: number }; pressure_curve: PressureCurve; }
export type SelectionFactorName = "target_fit" | "graph_affinity" | "novelty" | "role_weight" | "exploration" | "personal_preference";
export interface SelectionFactor { factor: SelectionFactorName; value: number; contribution: number; }
export interface CandidateDistributionItem { trackId: string; probability: number; }
export interface CandidateExplanation { trackId: string; probability: number; score: number; factors: SelectionFactor[]; neighbours: Array<{ id: string; weight: number }>; distribution: CandidateDistributionItem[]; pressure: CasePressure; target: TargetVector; }
export interface PlannedTrack { track: SongProfile; score: number; probability: number; target: TargetVector; cooldownRelaxed: boolean; explanation: CandidateExplanation; }
export interface AdaptiveRadioOptions { policy?: RadioPolicyConfig; graph?: SongGraphDocument; random?: () => number; explorationEnabled?: boolean; graphEnabled?: boolean; }

export const SONG_CATALOG_URL = "/audio/song_catalog.json";
export const SONG_GRAPH_URL = "/audio/song_graph.json";
export const RADIO_POLICY_URL = "/audio/radio_policy.json";
export const DEFAULT_RADIO_POLICY: RadioPolicyConfig = {
  schema_version: "fga-radio-policy-v2",
  graph_k: 4,
  cooldown_ms: 10 * 60 * 1000,
  recent_limit: 4,
  temperature: 0.16,
  exploration: 0.08,
  role_weights: { menu: 0.18, case_open: 0.08, case_close: 0.08, radio_gameplay: 1, other: 0 },
  factor_weights: { target_fit: 0.44, graph_affinity: 0.22, novelty: 0.18, role_weight: 0.06, exploration: 0.04, personal_preference: 0.06 },
  pressure_curve: { tempo: { start: 0.18, end: 0.88 }, energy: { start: 0.16, end: 0.84 }, tension: { start: 0.22, end: 0.88 } },
};

function clamp(value: number, lower = 0, upper = 1): number { return Math.min(upper, Math.max(lower, Number.isFinite(value) ? value : lower)); }
function round(value: number): number { return Number(value.toFixed(6)); }
function copyPressure(value: CasePressure): CasePressure { return { ...value }; }
function copyTarget(value: TargetVector): TargetVector { return { ...value }; }
function featureDistance(left: MusicVector, right: MusicVector): number { return Math.abs(left.arousal - right.arousal) * 0.35 + Math.abs(left.valence - right.valence) * 0.25 + Math.abs(left.tension - right.tension) * 0.25 + Math.abs(left.focus - right.focus) * 0.15; }
function vectorForSong(song: SongProfile): number[] { return song.vector?.length ? song.vector : [song.features.arousal, song.features.valence, song.features.tension, song.features.focus]; }
function targetForSong(song: SongProfile): TargetVector {
  // Use a fixed musical range instead of the catalogue min/max normalisation:
  // the latter creates large plateaus in this deliberately small soundtrack.
  const tempo = clamp((Number(song.tempo_bpm) - 80) / 80);
  return { tempo, energy: clamp(song.target?.energy ?? song.features.arousal), tension: clamp(song.target?.tension ?? song.features.tension) };
}
function cosine(left: number[], right: number[], musicWeight = 1, instrumentWeight = 0): number { const length = Math.min(left.length, right.length); const instrumentStart = instrumentWeight > 0 ? Math.max(0, length - 10) : length; const dot = left.reduce((sum, value, index) => { if (index >= length) return sum; const weight = index < instrumentStart ? musicWeight : instrumentWeight; return sum + weight * value * (right[index] ?? 0); }, 0); const leftNorm = Math.sqrt(left.reduce((sum, value, index) => index < length ? sum + (index < instrumentStart ? musicWeight : instrumentWeight) * value * value : sum, 0)); const rightNorm = Math.sqrt(right.reduce((sum, value, index) => index < length ? sum + (index < instrumentStart ? musicWeight : instrumentWeight) * value * value : sum, 0)); return leftNorm && rightNorm ? clamp((dot / (leftNorm * rightNorm) + 1) / 2) : 0; }
function isMusicVector(value: unknown): value is MusicVector { if (!value || typeof value !== "object") return false; const vector = value as Record<string, unknown>; return ["arousal", "valence", "tension", "focus"].every((key) => typeof vector[key] === "number" && Number.isFinite(vector[key]) && vector[key] >= 0 && vector[key] <= 1); }
function isTargetVector(value: unknown): value is TargetVector { if (!value || typeof value !== "object") return false; const vector = value as Record<string, unknown>; return ["tempo", "energy", "tension"].every((key) => typeof vector[key] === "number" && Number.isFinite(vector[key]) && vector[key] >= 0 && vector[key] <= 1); }
function isSongAttributes(value: unknown): value is SongAttributes { if (!value || typeof value !== "object") return false; const attributes = value as Record<string, unknown>; return ["tempo_band", "energy_band", "valence_band", "tension_band", "focus_band", "mode", "dynamic_band", "texture_band", "role"].every((key) => typeof attributes[key] === "string" && attributes[key].length > 0); }

export function pressureFromCase(input: CasePressureInput): CasePressure {
  const coinsStart = Math.max(0, Number(input.coinsStart) || 0);
  const timeStartSeconds = Math.max(0, Number(input.timeStartSeconds) || 0);
  const coinsLeft = clamp(Number(input.coinsLeft) / Math.max(coinsStart, 1)) * coinsStart;
  const timeLeftSeconds = clamp(Number(input.timeLeftSeconds) / Math.max(timeStartSeconds, 1)) * timeStartSeconds;
  const coinPressure = coinsStart > 0 ? 1 - clamp(coinsLeft / coinsStart) : 1;
  const timePressure = timeStartSeconds > 0 ? 1 - clamp(timeLeftSeconds / timeStartSeconds) : 1;
  return { coinsLeft, coinsStart, timeLeftSeconds, timeStartSeconds, pressure: round(clamp(Math.max(coinPressure, timePressure))) };
}

export function targetForPressure(pressure: number, policy: RadioPolicyConfig = DEFAULT_RADIO_POLICY): TargetVector {
  const value = clamp(pressure);
  const interpolate = (curve: { start: number; end: number }) => clamp(curve.start + (curve.end - curve.start) * value);
  return { tempo: round(interpolate(policy.pressure_curve.tempo)), energy: round(interpolate(policy.pressure_curve.energy)), tension: round(interpolate(policy.pressure_curve.tension)) };
}

export function validateSongCatalog(value: unknown): SongCatalogDocument {
  if (!value || typeof value !== "object") throw new Error("AUDIO_CATALOG_INVALID");
  const document = value as Partial<SongCatalogDocument>;
  if (!(["fga-radio-song-catalog-v1", "fga16-radio-song-profile-v2"] as string[]).includes(document.schema_version ?? "") || !Array.isArray(document.songs)) throw new Error("AUDIO_CATALOG_INVALID");
  const ids = new Set<string>();
  const songs = document.songs.map((raw) => {
    if (!raw || typeof raw !== "object") throw new Error("AUDIO_CATALOG_INVALID_SONG");
    const candidate = raw as SongProfile;
    if (!candidate.id || ids.has(candidate.id) || !candidate.path || !candidate.source_file || !candidate.prepared_file || !candidate.title || !isSongAttributes(candidate.attributes) || !Number.isFinite(candidate.duration_s) || candidate.duration_s <= 0 || !Number.isFinite(candidate.tempo_bpm) || candidate.tempo_bpm <= 0 || !isMusicVector(candidate.features) || !Array.isArray(candidate.tags) || (candidate.target !== undefined && !isTargetVector(candidate.target))) throw new Error(`AUDIO_CATALOG_INVALID_SONG:${candidate.id ?? "unknown"}`);
    ids.add(candidate.id);
    return { ...candidate, features: { ...candidate.features }, attributes: { ...candidate.attributes }, tags: [...candidate.tags], vector: candidate.vector ? [...candidate.vector] : undefined, memberships: candidate.memberships ? { ...candidate.memberships } : undefined, instrument_memberships: candidate.instrument_memberships ? { ...candidate.instrument_memberships } : undefined, target: candidate.target ? { ...candidate.target } : undefined };
  });
  return { schema_version: document.schema_version ?? "fga16-radio-song-profile-v2", analysis: document.analysis ?? { method: "unknown", source_count: songs.length, semantic_warning: "" }, songs };
}

export function buildSongGraph(songs: readonly SongProfile[], k = DEFAULT_RADIO_POLICY.graph_k): SongGraphDocument {
  const nodes = songs.filter((song) => (song.role ?? "radio_gameplay") !== "other").map((song) => ({ id: song.id, title: song.title, role: song.role ?? "radio_gameplay", memberships: song.memberships ?? {}, vector: vectorForSong(song) }));
  const instrumentAvailable = songs.some((song) => Object.values(song.instrument_memberships ?? {}).some((value) => typeof value === "number"));
  const graphWeights = instrumentAvailable ? { music: 0.7, instruments: 0.3 } : { music: 1, instruments: 0 };
  const edges: SongGraphEdge[] = [];
  for (const source of nodes) {
    const neighbours = nodes.filter((target) => target.id !== source.id).map((target) => ({ target, weight: round(cosine(source.vector, target.vector, graphWeights.music, graphWeights.instruments)) })).sort((left, right) => right.weight - left.weight || left.target.id.localeCompare(right.target.id)).slice(0, Math.max(1, k));
    neighbours.forEach(({ target, weight }) => edges.push({ source: source.id, target: target.id, weight }));
  }
  return { schema_version: "fga-radio-song-graph-v2", k, graph_weights: graphWeights, nodes, edges: edges.sort((left, right) => left.source.localeCompare(right.source) || left.target.localeCompare(right.target)) };
}

export async function loadSongCatalog(fetcher: typeof fetch = fetch, url = SONG_CATALOG_URL): Promise<SongProfile[]> { const response = await fetcher(url); if (!response.ok) throw new Error(`AUDIO_CATALOG_UNAVAILABLE:${response.status}`); return validateSongCatalog(await response.json()).songs; }
export async function loadSongGraph(fetcher: typeof fetch = fetch, url = SONG_GRAPH_URL): Promise<SongGraphDocument> { const response = await fetcher(url); if (!response.ok) throw new Error(`AUDIO_GRAPH_UNAVAILABLE:${response.status}`); const graph = await response.json() as SongGraphDocument; if (!graph.schema_version?.startsWith("fga-radio-song-graph-v") || !Array.isArray(graph.nodes) || !Array.isArray(graph.edges)) throw new Error("AUDIO_GRAPH_INVALID"); return graph; }
export async function loadRadioPolicy(fetcher: typeof fetch = fetch, url = RADIO_POLICY_URL): Promise<RadioPolicyConfig> {
  const response = await fetcher(url);
  if (!response.ok) throw new Error(`AUDIO_POLICY_UNAVAILABLE:${response.status}`);
  const raw = await response.json() as Partial<RadioPolicyConfig>;
  return {
    ...DEFAULT_RADIO_POLICY,
    ...raw,
    role_weights: { ...DEFAULT_RADIO_POLICY.role_weights, ...(raw.role_weights ?? {}) },
    factor_weights: { ...DEFAULT_RADIO_POLICY.factor_weights, ...(raw.factor_weights ?? {}) },
    pressure_curve: {
      ...DEFAULT_RADIO_POLICY.pressure_curve,
      ...(raw.pressure_curve ?? {}),
      tempo: { ...DEFAULT_RADIO_POLICY.pressure_curve.tempo, ...(raw.pressure_curve?.tempo ?? {}) },
      energy: { ...DEFAULT_RADIO_POLICY.pressure_curve.energy, ...(raw.pressure_curve?.energy ?? {}) },
      tension: { ...DEFAULT_RADIO_POLICY.pressure_curve.tension, ...(raw.pressure_curve?.tension ?? {}) },
    },
  };
}

export class AdaptiveRadioModel {
  private readonly songsById: ReadonlyMap<string, SongProfile>;
  private readonly graph: SongGraphDocument;
  private readonly policy: RadioPolicyConfig;
  private readonly random: () => number;
  private readonly explorationEnabled: boolean;
  private readonly graphEnabled: boolean;
  private readonly lastPlayedAt = new Map<string, number>();
  private readonly stationChanges = new Map<string, number>();
  private readonly recentPath: string[] = [];
  private pressureValue: CasePressure = pressureFromCase({ coinsLeft: 1, coinsStart: 1, timeLeftSeconds: 1, timeStartSeconds: 1 });
  private currentTrackId: string | null = null;
  private currentStartedAtMs: number | null = null;
  private plannedValue: PlannedTrack | null = null;

  constructor(songs: readonly SongProfile[], options: AdaptiveRadioOptions = {}) {
    const catalog = validateSongCatalog({ schema_version: "fga16-radio-song-profile-v2", analysis: { method: "runtime catalog", source_count: songs.length, semantic_warning: "" }, songs }).songs;
    if (!catalog.length) throw new Error("AUDIO_CATALOG_EMPTY");
    this.songsById = new Map(catalog.map((song) => [song.id, song]));
    this.policy = options.policy ?? DEFAULT_RADIO_POLICY;
    this.graph = options.graph ?? buildSongGraph(catalog, this.policy.graph_k);
    this.random = options.random ?? Math.random;
    this.explorationEnabled = options.explorationEnabled ?? true;
    this.graphEnabled = options.graphEnabled ?? true;
  }
  get activeTrackId(): string | null { return this.currentTrackId; }
  get pressure(): CasePressure { return copyPressure(this.pressureValue); }
  get target(): TargetVector { return targetForPressure(this.pressureValue.pressure, this.policy); }
  get graphDocument(): SongGraphDocument { return this.graph; }
  get policyConfig(): RadioPolicyConfig { return this.policy; }
  get recentTrackIds(): string[] { return [...this.recentPath]; }
  get stationChangeCounts(): ReadonlyMap<string, number> { return new Map(this.stationChanges); }
  track(trackId: string): SongProfile { const value = this.songsById.get(trackId); if (!value) throw new Error(`AUDIO_TRACK_UNKNOWN:${trackId}`); return value; }
  setCasePressure(input: CasePressureInput): CasePressure { this.pressureValue = pressureFromCase(input); if (this.currentTrackId !== null) this.plannedValue = null; return this.pressure; }

  startTrack(trackId: string, atMs: number): void { if (this.currentTrackId !== null) throw new Error("AUDIO_TRACK_ALREADY_PLAYING"); this.activate(this.track(trackId), atMs); }
  planNext(atMs: number, pressure?: CasePressureInput): PlannedTrack {
    if (pressure) this.setCasePressure(pressure);
    if (!Number.isFinite(atMs) || atMs < 0) throw new Error("AUDIO_PLAN_INVALID_TIME");
    const candidates = this.availableCandidates(atMs);
    const ranked = rankRadioCandidates({ songs: candidates.songs, graph: this.graph, policy: this.policy, currentTrackId: this.currentTrackId, target: this.target, lastPlayedAt: this.lastPlayedAt, stationChanges: this.stationChanges, atMs, explorationEnabled: this.explorationEnabled, graphEnabled: this.graphEnabled });
    const selected = this.sample(ranked);
    if (!selected) throw new Error("AUDIO_NO_NEXT_TRACK");
    this.plannedValue = { track: selected.track, score: round(selected.score), probability: round(selected.probability), target: this.target, cooldownRelaxed: candidates.cooldownRelaxed, explanation: { trackId: selected.track.id, probability: round(selected.probability), score: round(selected.score), factors: selected.factors, neighbours: selected.neighbours, distribution: ranked.map((item) => ({ trackId: item.track.id, probability: round(item.probability) })), pressure: this.pressure, target: this.target } };
    return this.plannedValue;
  }
  finishTrack(atMs: number): PlannedTrack { if (this.currentTrackId === null || this.currentStartedAtMs === null) throw new Error("AUDIO_NO_ACTIVE_TRACK"); if (atMs < this.currentStartedAtMs) throw new Error("AUDIO_TRACK_FINISHED_TOO_EARLY"); const plan = this.plannedValue ?? this.planNext(atMs); this.activate(plan.track, atMs); this.plannedValue = null; return plan; }
  changeStation(atMs: number): PlannedTrack { if (this.currentTrackId === null || this.currentStartedAtMs === null) throw new Error("AUDIO_NO_ACTIVE_TRACK"); if (atMs < this.currentStartedAtMs) throw new Error("AUDIO_STATION_CHANGED_TOO_EARLY"); this.stationChanges.set(this.currentTrackId, (this.stationChanges.get(this.currentTrackId) ?? 0) + 1); return this.planNext(atMs); }

  private activate(track: SongProfile, atMs: number): void { this.currentTrackId = track.id; this.currentStartedAtMs = atMs; this.lastPlayedAt.set(track.id, atMs); this.recentPath.push(track.id); while (this.recentPath.length > this.policy.recent_limit) this.recentPath.shift(); }
  private selectable(): SongProfile[] { return [...this.songsById.values()].filter((song) => (this.policy.role_weights[song.role ?? "radio_gameplay"] ?? 0) > 0); }
  private availableCandidates(atMs: number): { songs: SongProfile[]; cooldownRelaxed: boolean } {
    const pool = this.selectable().filter((song) => song.id !== this.currentTrackId);
    const eligible = (relax: boolean) => pool.filter((song) => relax || this.lastPlayedAt.get(song.id) === undefined || atMs - (this.lastPlayedAt.get(song.id) ?? 0) >= this.policy.cooldown_ms);
    const fresh = eligible(false);
    const base = fresh.length ? fresh : eligible(true);
    return { songs: base, cooldownRelaxed: fresh.length === 0 };
  }
  private sample<T extends { probability: number }>(items: T[]): T | null { if (!items.length) return null; const target = clamp(this.random()); let cursor = 0; for (const item of items) { cursor += item.probability; if (target <= cursor) return item; } return items[items.length - 1]; }
}

export class AdaptiveRadioPlayer {
  constructor(private readonly model: AdaptiveRadioModel, private readonly audio: Pick<AudioManager, "play"> & Partial<Pick<AudioManager, "stopAll">>, private readonly clock: () => number = () => Date.now()) {}
  async start(initialTrackId?: string, userInitiated = true): Promise<"PLAYING" | "FALLBACK" | "SUPPRESSED"> { const now = this.clock(); const first = initialTrackId ? this.model.track(initialTrackId) : this.model.planNext(now).track; this.model.startTrack(first.id, now); return this.play(first, userInitiated); }
  async changeStation(_userInitiated = true): Promise<"QUEUED"> { this.model.changeStation(this.clock()); return "QUEUED"; }
  private play(track: SongProfile, userInitiated: boolean): Promise<"PLAYING" | "FALLBACK" | "SUPPRESSED"> { return this.audio.play({ id: track.id, src: track.path, bus: "music" }, { userInitiated, onEnded: () => { const next = this.model.finishTrack(this.clock()); void this.play(next.track, true); } }); }
}
