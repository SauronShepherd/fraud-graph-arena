import type { RadioPolicyConfig, SelectionFactor, SongGraphDocument, SongProfile, TargetVector } from "./adaptiveRadio";

export interface RankedRadioCandidate {
  track: SongProfile;
  score: number;
  probability: number;
  factors: SelectionFactor[];
  stationChanges: number;
  neighbours: Array<{ id: string; weight: number }>;
}

export function rankRadioCandidates(input: {
  songs: readonly SongProfile[];
  graph: SongGraphDocument;
  policy: RadioPolicyConfig;
  currentTrackId: string | null;
  target: TargetVector;
  lastPlayedAt?: ReadonlyMap<string, number>;
  stationChanges?: ReadonlyMap<string, number>;
  atMs?: number;
  explorationEnabled?: boolean;
  graphEnabled?: boolean;
}): RankedRadioCandidate[];
