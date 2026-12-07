function clamp(value, lower = 0, upper = 1) {
  const numeric = Number(value);
  return Math.min(upper, Math.max(lower, Number.isFinite(numeric) ? numeric : lower));
}

function round(value) {
  return Number(Number(value).toFixed(6));
}

function targetForSong(song) {
  return song.target ?? {
    tempo: clamp(song.tempo_bpm / 180),
    energy: clamp(song.features.arousal),
    tension: clamp(song.features.tension),
  };
}

function personalPreferenceForSong(song, stationChanges) {
  const changes = Math.max(0, Number(stationChanges?.get(song.id) ?? 0));
  return 1 / (1 + changes);
}

/** The one shared ranking implementation used by the game and the offline lab. */
export function rankRadioCandidates({ songs, graph, policy, currentTrackId, target, lastPlayedAt = new Map(), stationChanges = new Map(), atMs = 0, explorationEnabled = true, graphEnabled = true }) {
  let pool = songs.filter((song) => (policy.role_weights[song.role ?? "radio_gameplay"] ?? 0) > 0 && song.id !== currentTrackId);
  const neighbours = currentTrackId ? new Set(graph.edges.filter((edge) => edge.source === currentTrackId).map((edge) => edge.target)) : new Set();
  const graphPool = graphEnabled && currentTrackId ? pool.filter((song) => neighbours.has(song.id)) : [];
  if (graphPool.length) pool = graphPool;
  const scored = pool.map((track) => {
    const songTarget = targetForSong(track);
    const targetFit = clamp(1 - (Math.abs(songTarget.tempo - target.tempo) * 0.45 + Math.abs(songTarget.energy - target.energy) * 0.30 + Math.abs(songTarget.tension - target.tension) * 0.25));
    const edge = currentTrackId ? graph.edges.find((candidate) => candidate.source === currentTrackId && candidate.target === track.id) : undefined;
    const graphAffinity = edge?.weight ?? 0.25;
    const lastPlayed = lastPlayedAt.get(track.id);
    const novelty = lastPlayed === undefined ? 1 : clamp((atMs - lastPlayed) / Math.max(policy.cooldown_ms, 1));
    const personalPreference = personalPreferenceForSong(track, stationChanges);
    const roleWeight = clamp(policy.role_weights[track.role ?? "radio_gameplay"] ?? 0);
    const exploration = explorationEnabled ? (lastPlayed === undefined ? 1 : 0.5) : 0;
    const values = [
      ["target_fit", targetFit, policy.factor_weights.target_fit],
      ["graph_affinity", graphAffinity, policy.factor_weights.graph_affinity],
      ["novelty", novelty, policy.factor_weights.novelty],
      ["personal_preference", personalPreference, policy.factor_weights.personal_preference],
      ["role_weight", roleWeight, policy.factor_weights.role_weight],
      ["exploration", exploration, policy.factor_weights.exploration],
    ];
    const factors = values.map(([factor, value, weight]) => ({ factor, value: round(value), contribution: round(value * weight) }));
    return { track, score: round(factors.reduce((sum, factor) => sum + factor.contribution, 0)), factors, stationChanges: Math.max(0, Number(stationChanges.get(track.id) ?? 0)), neighbours: edge ? [{ id: edge.target, weight: edge.weight }] : [] };
  });
  if (!scored.length) return [];
  const maximum = Math.max(...scored.map((item) => item.score));
  const exponentials = scored.map((item) => Math.exp((item.score - maximum) / Math.max(0.01, policy.temperature)));
  const total = exponentials.reduce((sum, value) => sum + value, 0) || 1;
  const exploration = explorationEnabled ? clamp(policy.exploration) : 0;
  const mixed = exponentials.map((value) => exploration / scored.length + (1 - exploration) * value / total);
  const mixedTotal = mixed.reduce((sum, value) => sum + value, 0) || 1;
  return scored.map((item, index) => ({ ...item, probability: mixed[index] / mixedTotal })).sort((left, right) => right.probability - left.probability || left.track.id.localeCompare(right.track.id));
}
