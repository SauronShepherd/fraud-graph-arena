import { beforeEach, describe, expect, it } from "vitest";
import { readBoardState, writeBoardState } from "./boardPersistence";
import type { Graph } from "../api/contracts";

const graph = { nodes: [{ record_id: "N1" }], edges: [{ relationship_id: "E1" }] } as unknown as Graph;

describe("board persistence", () => {
  beforeEach(() => sessionStorage.clear());

  it("round-trips selections and filters stale ids", () => {
    writeBoardState("round-1", { fraudRecordIds: ["N1", "STALE"], claimIds: ["C1"], favoriteTargets: [{ kind: "node", id: "N1" }, { kind: "edge", id: "E1" }, { kind: "node", id: "STALE" }] });
    expect(readBoardState("round-1", graph, [{ claim_id: "C1", label: "Claim", claim_type: "ROLE", required: true }])).toEqual({ fraudRecordIds: ["N1"], claimIds: ["C1"], favoriteTargets: [{ kind: "node", id: "N1" }, { kind: "edge", id: "E1" }] });
  });

  it("keeps state isolated by round id", () => {
    writeBoardState("round-1", { fraudRecordIds: ["N1"], claimIds: [], favoriteTargets: [] });
    expect(readBoardState("round-2", graph, [])).toEqual({ fraudRecordIds: [], claimIds: [], favoriteTargets: [] });
  });
});
