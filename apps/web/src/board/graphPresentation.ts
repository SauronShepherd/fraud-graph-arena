import type { Graph, GraphEdge, GraphNode } from "../api/contracts";
import {
  GRAPH_ENGINE_STATUSES,
  type GraphEngineEdge,
  type GraphEngineNode,
  type GraphEngineSnapshot,
  type GraphEngineStatus,
} from "../graph-engine";

export type GraphPresentationContext = {
  fraudRecordIds?: readonly string[];
  investigatedRecordIds?: readonly string[];
};

const hubTypes = new Set([
  "ORGANIZATION_RECORD",
  "ORG_RECORD",
  "BANK_RECORD",
  "CLAIM_CLUSTER",
]);
const iconByType: Record<string, string> = {
  PERSON_RECORD: "●",
  ORGANIZATION_RECORD: "▦",
  ORG_RECORD: "▣",
  DEVICE_RECORD: "⌁",
  ADDRESS_RECORD: "⌂",
  ACCOUNT_RECORD: "◇",
  CASH_RECORD: "◇",
  BANK_RECORD: "▥",
  CLAIM_CLUSTER: "✦",
  DOCUMENT_RECORD: "▤",
  MESSAGE_RECORD: "▤",
  EVENT_RECORD: "◷",
};

function statusFor(
  node: GraphNode,
  context: GraphPresentationContext,
): GraphEngineStatus {
  const explicitStatus = node.status?.toUpperCase().replaceAll("-", "_");
  if (
    explicitStatus === "CANDIDATE" ||
    explicitStatus === "DISCARDED" ||
    explicitStatus === "INVESTIGATED" ||
    explicitStatus === "UNINVESTIGATED" ||
    explicitStatus === "FRAUD_CONFIRMED"
  )
    return explicitStatus;
  if (context.fraudRecordIds?.includes(node.record_id)) return "CANDIDATE";
  const subtype = `${node.record_subtype} ${node.safe_summary}`.toUpperCase();
  if (subtype.includes("DISCARD")) return "DISCARDED";
  if (subtype.includes("CANDIDATE")) return "CANDIDATE";
  if (context.investigatedRecordIds?.includes(node.record_id))
    return "INVESTIGATED";
  return "UNINVESTIGATED";
}

function connectedComponents(graph: Graph): Map<string, string> {
  const adjacency = new Map<string, string[]>();
  graph.nodes.forEach((node) => adjacency.set(node.record_id, []));
  graph.edges.forEach((edge) => {
    adjacency.get(edge.source_record_id)?.push(edge.target_record_id);
    adjacency.get(edge.target_record_id)?.push(edge.source_record_id);
  });
  const clusters = new Map<string, string>();
  let component = 0;
  for (const node of graph.nodes) {
    if (clusters.has(node.record_id)) continue;
    const id = `component-${component++}`;
    const queue = [node.record_id];
    clusters.set(node.record_id, id);
    while (queue.length) {
      const current = queue.shift()!;
      for (const next of adjacency.get(current) ?? []) {
        if (!clusters.has(next)) {
          clusters.set(next, id);
          queue.push(next);
        }
      }
    }
  }
  return clusters;
}

function initialPositions(graph: Graph): Map<string, { x: number; y: number }> {
  const positions = new Map<string, { x: number; y: number }>();
  // Keep a deterministic minimum spacing for every node. The previous
  // component-orbit layout collapsed large components into the same small
  // ellipse, causing hundreds of nodes to overlap. Zoom and pan are the
  // intended way to inspect dense graphs; the initial projection must remain
  // legible and collision-free instead of pretending everything fits.
  const count = graph.nodes.length;
  const columns = Math.max(1, Math.ceil(Math.sqrt(count)));
  const rows = Math.max(1, Math.ceil(count / columns));
  const compact = count <= 20;
  const horizontalGap = compact ? 150 : 96;
  const verticalGap = compact ? 132 : 96;
  const originX = compact ? 560 - ((columns - 1) * horizontalGap) / 2 : 80;
  const originY = compact ? 310 - ((rows - 1) * verticalGap) / 2 : 80;
  graph.nodes.forEach((node, index) => {
    positions.set(node.record_id, {
      x: originX + (index % columns) * horizontalGap,
      y: originY + Math.floor(index / columns) * verticalGap,
    });
  });
  return positions;
}

export function toGraphEngineSnapshot(
  graph: Graph,
  context: GraphPresentationContext = {},
): GraphEngineSnapshot {
  const clusters = connectedComponents(graph);
  const positions = initialPositions(graph);
  const nodes: GraphEngineNode[] = graph.nodes.map((node) => ({
    id: node.record_id,
    recordType: node.record_type,
    label: node.label,
    status: statusFor(node, context),
    position: positions.get(node.record_id) ?? { x: 560, y: 310 },
    clusterId: clusters.get(node.record_id) ?? "component-0",
    icon: iconByType[node.record_type] ?? "○",
  }));
  const edges: GraphEngineEdge[] = graph.edges.map((edge) => ({
    id: edge.relationship_id,
    sourceId: edge.source_record_id,
    targetId: edge.target_record_id,
    relationshipFamily: edge.relationship_family,
    relationshipType: edge.relationship_type,
    directed: edge.directed,
    confidence: edge.provenance.toLowerCase().includes("document")
      ? "documented"
      : "medium",
    origin: "detected",
  }));
  return { version: graph.projection_version, nodes, edges };
}

export function graphStatusList(): readonly GraphEngineStatus[] {
  return GRAPH_ENGINE_STATUSES;
}
export function isHub(node: GraphEngineNode): boolean {
  return hubTypes.has(node.recordType);
}
export function graphEdgeIdealLength(edge: GraphEngineEdge): number {
  return ["TRANSACTIONAL", "DIRECT_SOURCE"].includes(edge.relationshipFamily)
    ? 132
    : 96;
}
