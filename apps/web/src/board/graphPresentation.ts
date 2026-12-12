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

export type GraphPoint = { x: number; y: number };

/** The SVG viewport is intentionally smaller than the deterministic graph world. */
export const GRAPH_VIEWPORT = { width: 1120, height: 620 } as const;
export const GRAPH_LAYOUT_GAP = 118;
const GRAPH_LAYOUT_PADDING = 80;

/**
 * Keep medium graphs readable in the board's shallow investigation lane while
 * preserving the smaller deterministic world step for genuinely dense graphs.
 */
export function graphLayoutGap(count: number): number {
  if (count <= 20) return 150;
  if (count <= 40) return 132;
  if (count <= 120) return 124;
  return GRAPH_LAYOUT_GAP;
}

export function graphVerticalGap(count: number): number {
  return count > 220 ? 164 : count > 120 ? 132 : graphLayoutGap(count);
}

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

function denseGridShape(count: number) {
  const columns = Math.max(1, Math.ceil(Math.sqrt(Math.max(count, 1))));
  return { columns, rows: Math.max(1, Math.ceil(Math.max(count, 1) / columns)) };
}

function radialMaxRadius(count: number): number {
  if (count <= 1) return 0;
  const gap = graphLayoutGap(count);
  let remaining = count - 1;
  let ring = 0;
  let radius = 0;
  while (remaining > 0) {
    radius = 120 + ring * gap;
    const capacity = Math.max(6, Math.floor((Math.PI * 2 * radius) / gap));
    remaining -= capacity;
    ring += 1;
  }
  return radius;
}

export function graphWorldBounds(count: number) {
  const { columns, rows } = denseGridShape(count);
  const gap = graphLayoutGap(count);
  const verticalGap = graphVerticalGap(count);
  const gridWidth = (columns - 1) * gap + GRAPH_LAYOUT_PADDING * 2;
  const gridHeight = (rows - 1) * verticalGap + GRAPH_LAYOUT_PADDING * 2;
  const radialDiameter = radialMaxRadius(count) * 2 + GRAPH_LAYOUT_PADDING * 2;
  const width = Math.max(GRAPH_VIEWPORT.width, gridWidth, radialDiameter);
  const height = Math.max(GRAPH_VIEWPORT.height, gridHeight, radialDiameter);
  return {
    minX: GRAPH_LAYOUT_PADDING / 2,
    maxX: width - GRAPH_LAYOUT_PADDING / 2,
    minY: GRAPH_LAYOUT_PADDING / 2,
    maxY: height - GRAPH_LAYOUT_PADDING / 2,
  };
}

export function graphGridPositions(ids: readonly string[]): Map<string, GraphPoint> {
  const count = ids.length;
  const { columns, rows } = denseGridShape(count);
  const compact = count <= 20;
  const gap = graphLayoutGap(count);
  const verticalGap = graphVerticalGap(count);
  const world = graphWorldBounds(count);
  const contentWidth = (columns - 1) * gap;
  const contentHeight = (rows - 1) * (compact ? 132 : verticalGap);
  const originX = compact
    ? GRAPH_VIEWPORT.width / 2 - contentWidth / 2
    : (world.minX + world.maxX - contentWidth) / 2;
  const originY = compact
    ? GRAPH_VIEWPORT.height / 2 - contentHeight / 2
    : (world.minY + world.maxY - contentHeight) / 2;
  return new Map(ids.map((id, index) => [id, {
    x: originX + (index % columns) * gap,
    y: originY + Math.floor(index / columns) * (compact ? 132 : verticalGap),
  }]));
}

export function graphRadialPositions(ids: readonly string[]): Map<string, GraphPoint> {
  const world = graphWorldBounds(ids.length);
  const gap = graphLayoutGap(ids.length);
  const center = { x: (world.minX + world.maxX) / 2, y: (world.minY + world.maxY) / 2 };
  const positions: [string, GraphPoint][] = [];
  if (ids.length > 0) positions.push([ids[0], center]);
  let cursor = 1;
  let ring = 0;
  while (cursor < ids.length) {
    const radius = 120 + ring * gap;
    const capacity = Math.max(6, Math.floor((Math.PI * 2 * radius) / gap));
    const count = Math.min(capacity, ids.length - cursor);
    for (let index = 0; index < count; index += 1) {
      const angle = ((index / count) * Math.PI * 2) - Math.PI / 2;
      positions.push([ids[cursor], {
        x: center.x + Math.cos(angle) * radius,
        y: center.y + Math.sin(angle) * radius,
      }]);
      cursor += 1;
    }
    ring += 1;
  }
  return new Map(positions);
}

function initialPositions(graph: Graph): Map<string, GraphPoint> {
  // Dense graphs live in a deterministic virtual world. They are never
  // compressed into the viewport; pan and zoom are the intended inspection
  // tools, while the semantic list remains the accessible fallback.
  return graphGridPositions(graph.nodes.map((node) => node.record_id));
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
