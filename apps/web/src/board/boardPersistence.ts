import type { Graph, EvidenceClaimOption } from "../api/contracts";
import type { GraphTarget } from "./GraphContextPanel";

const STORAGE_VERSION = 1;

export interface BoardPersistedState {
  fraudRecordIds: string[];
  claimIds: string[];
  favoriteTargets: GraphTarget[];
}

function storageKey(roundId: string): string {
  return `fga:board-state:${roundId}`;
}

export function readBoardState(roundId: string, graph: Graph, claims: EvidenceClaimOption[]): BoardPersistedState {
  const empty = { fraudRecordIds: [], claimIds: [], favoriteTargets: [] };
  try {
    const raw = globalThis.sessionStorage?.getItem(storageKey(roundId));
    if (!raw) return empty;
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== "object" || (parsed as { version?: unknown }).version !== STORAGE_VERSION) return empty;
    const value = parsed as Partial<BoardPersistedState>;
    const nodeIds = new Set(graph.nodes.map((node) => node.record_id));
    const edgeIds = new Set(graph.edges.map((edge) => edge.relationship_id));
    const claimIds = new Set(claims.map((claim) => claim.claim_id));
    const strings = (input: unknown, allowed: Set<string>) => Array.isArray(input)
      ? input.filter((id): id is string => typeof id === "string" && allowed.has(id))
      : [];
    const targets = Array.isArray(value.favoriteTargets)
      ? value.favoriteTargets.filter((target): target is GraphTarget => Boolean(target) && typeof target === "object"
        && ((target as GraphTarget).kind === "node" || (target as GraphTarget).kind === "edge")
        && typeof (target as GraphTarget).id === "string"
        && ((target as GraphTarget).kind === "node" ? nodeIds.has((target as GraphTarget).id) : edgeIds.has((target as GraphTarget).id)))
      : [];
    return {
      fraudRecordIds: strings(value.fraudRecordIds, nodeIds),
      claimIds: strings(value.claimIds, claimIds),
      favoriteTargets: targets,
    };
  } catch {
    return empty;
  }
}

export function writeBoardState(roundId: string, state: BoardPersistedState): void {
  try {
    globalThis.sessionStorage?.setItem(storageKey(roundId), JSON.stringify({ version: STORAGE_VERSION, ...state }));
  } catch {
    // Board state remains usable when storage is unavailable.
  }
}
