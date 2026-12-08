import { describe, expect, it } from "vitest";
import { toGraphEngineSnapshot } from "./graphPresentation";
import type { Graph } from "../api/contracts";

const graphForStatus = (status?: string, safeSummary = "") => ({
  projection_version: "1",
  nodes: [{ record_id: "N1", record_type: "PERSON_RECORD", record_subtype: "", label: "Node", source_system_id: "test", provenance_ref: "r1", safe_summary: safeSummary, ...(status ? { status } : {}) }],
  edges: [],
  node_count: 1,
  edge_count: 0,
}) satisfies Graph;

describe("graph presentation statuses", () => {
  it.each([
    ["FRAUD_CONFIRMED", "FRAUD_CONFIRMED"],
    ["CANDIDATE", "CANDIDATE"],
    ["DISCARDED", "DISCARDED"],
    ["INVESTIGATED", "INVESTIGATED"],
    ["UNINVESTIGATED", "UNINVESTIGATED"],
  ])("preserves explicit %s status", (status, expected) => {
    const snapshot = toGraphEngineSnapshot(graphForStatus(status, "candidate discarded"));
    expect(snapshot.nodes[0].status).toBe(expected);
  });

  it("uses legacy text only when status is absent", () => {
    const snapshot = toGraphEngineSnapshot(graphForStatus(undefined, "candidate evidence"));
    expect(snapshot.nodes[0].status).toBe("CANDIDATE");
  });
});
