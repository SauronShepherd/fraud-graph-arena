const LAST_ROUND_KEY = "fga.lastRoundId";

export function rememberRound(roundId: string): void {
  try { window.localStorage.setItem(LAST_ROUND_KEY, roundId); } catch { /* storage can be disabled or quota-limited */ }
}

export function recalledRound(): string | null {
  try { return window.localStorage.getItem(LAST_ROUND_KEY); } catch { return null; }
}

export function forgetRound(): void {
  try { window.localStorage.removeItem(LAST_ROUND_KEY); } catch { /* storage can be disabled */ }
}
