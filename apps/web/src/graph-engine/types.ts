export const GRAPH_ENGINE_STATUSES = [
  "UNINVESTIGATED",
  "CANDIDATE",
  "INVESTIGATED",
  "FRAUD_CONFIRMED",
  "DISCARDED",
] as const;

export type GraphEngineStatus = (typeof GRAPH_ENGINE_STATUSES)[number];
export type GraphEnginePosition = { x: number; y: number };

export type GraphEngineNode = {
  readonly id: string;
  readonly recordType: string;
  readonly label: string;
  readonly status: GraphEngineStatus;
  readonly position: GraphEnginePosition;
  readonly clusterId: string;
  readonly icon: string;
};

export type GraphEngineEdge = {
  readonly id: string;
  readonly sourceId: string;
  readonly targetId: string;
  readonly relationshipFamily: string;
  readonly relationshipType: string;
  readonly directed: boolean;
  readonly confidence: "low" | "medium" | "high" | "documented";
  readonly origin?: "detected" | "investigator-added";
};

export type GraphEngineSnapshot = {
  readonly version: string;
  readonly nodes: readonly GraphEngineNode[];
  readonly edges: readonly GraphEngineEdge[];
};
