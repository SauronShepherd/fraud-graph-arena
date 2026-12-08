function clamp(value, lower = 0, upper = 1) {
  const numeric = Number(value);
  return Math.min(upper, Math.max(lower, Number.isFinite(numeric) ? numeric : lower));
}

function round(value) {
  return Number(Number(value).toFixed(6));
}

function targetForSong(song) {
  // The catalogue's min/max normalisation collapses this small soundtrack into
  // a few plateaus. A fixed musical range keeps the pressure target useful and
  // reproducible without adding a learned model to the game.
  const tempo = clamp((Number(song.tempo_bpm) - 80) / 80);
  return {
    tempo,
    energy: clamp(song.target?.energy ?? song.features.arousal),
    tension: clamp(song.target?.tension ?? song.features.tension),
  };
}

/** The one shared ranking implementation used by the game and the offline lab. */
export function rankRadioCandidates({ songs, graph, policy, currentTrackId, target, lastPlayedAt = new Map(), stationChanges = new Map(), atMs = 0, explorationEnabled = true, graphEnabled = true }) {
  let pool = songs.filter((song) => (policy.role_weights[song.role ?? "radio_gameplay"] ?? 0) > 0 && song.id !== currentTrackId);
  const neighbours = currentTrackId ? new Set(graph.edges.filter((edge) => edge.source === currentTrackId).map((edge) => edge.target)) : new Set();
  const scored = pool.map((track) => {
    const songTarget = targetForSong(track);
    // Pressure is intentionally tempo-led: energy and tension still shape the
    // mood, but they must not flatten the main pressure signal in a small
    // catalogue with a broad tempo range.
    const targetFit = clamp(1 - (Math.abs(songTarget.tempo - target.tempo) * 0.95 + Math.abs(songTarget.energy - target.energy) * 0.03 + Math.abs(songTarget.tension - target.tension) * 0.02));
    const edge = currentTrackId ? graph.edges.find((candidate) => candidate.source === currentTrackId && candidate.target === track.id) : undefined;
    // Similarity is a preference, not a hard gate: pressure can still select
    // a better-fitting song outside the local neighbourhood.
    const graphAffinity = graphEnabled && currentTrackId ? (edge?.weight ?? 0.15) : 0.15;
    const lastPlayed = lastPlayedAt.get(track.id);
    const novelty = lastPlayed === undefined ? 1 : clamp((atMs - lastPlayed) / Math.max(policy.cooldown_ms, 1));
    const roleWeight = clamp(policy.role_weights[track.role ?? "radio_gameplay"] ?? 0);
    const exploration = explorationEnabled ? (lastPlayed === undefined ? 1 : 0.5) : 0;
    const changes = Math.max(0, Number(stationChanges.get(track.id) ?? 0));
    // One skip is a gentle signal, not a ban. Repeated skips lower the
    // probability progressively while leaving the song discoverable.
    const personalPreference = clamp(1 / (1 + changes));
    const values = [
      ["target_fit", targetFit, policy.factor_weights.target_fit],
      ["graph_affinity", graphAffinity, policy.factor_weights.graph_affinity],
      ["novelty", novelty, policy.factor_weights.novelty],
      ["role_weight", roleWeight, policy.factor_weights.role_weight],
      ["exploration", exploration, policy.factor_weights.exploration],
      ["personal_preference", personalPreference, policy.factor_weights.personal_preference ?? 0],
    ];
    const factors = values.map(([factor, value, weight]) => ({ factor, value: round(value), contribution: round(value * weight) }));
    return { track, score: round(factors.reduce((sum, factor) => sum + factor.contribution, 0)), factors, neighbours: edge ? [{ id: edge.target, weight: edge.weight }] : [] };
  });
  if (!scored.length) return [];
  const maximum = Math.max(...scored.map((item) => item.score));
  const exponentials = scored.map((item) => {
    const preference = item.factors.find((factor) => factor.factor === "personal_preference")?.value ?? 1;
    // A skipped track remains discoverable, but repeated skips must influence
    // the distribution even when the pressure-fit score dominates softmax.
    return Math.exp((item.score - maximum) / Math.max(0.01, policy.temperature)) * Math.max(0.05, preference);
  });
  const total = exponentials.reduce((sum, value) => sum + value, 0) || 1;
  const exploration = explorationEnabled ? clamp(policy.exploration) : 0;
  const mixed = exponentials.map((value) => exploration / scored.length + (1 - exploration) * value / total);
  const mixedTotal = mixed.reduce((sum, value) => sum + value, 0) || 1;
  return scored.map((item, index) => ({ ...item, probability: mixed[index] / mixedTotal })).sort((left, right) => right.probability - left.probability || left.track.id.localeCompare(right.track.id));
}
