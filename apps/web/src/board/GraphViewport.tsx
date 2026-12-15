import {
  useEffect,
  useMemo,
  useRef,
  useState,
  type PointerEvent as ReactPointerEvent,
} from "react";
import type { Graph } from "../api/contracts";
import { stepGraphPhysics, type GraphPhysicsVelocity } from "../graph-engine";
import {
  GRAPH_VIEWPORT,
  graphEdgeIdealLength,
  graphGridPositions,
  graphRadialPositions,
  graphWorldBounds,
  isHub,
  toGraphEngineSnapshot,
} from "./graphPresentation";
import { GRAPH_RELATIONSHIP_TOKENS } from "./graphTokens";
import { routeGraphEdge } from "./graphEdgeRouting";

export interface GraphViewProps {
  graph: Graph;
  heading?: string;
  graphAriaLabel?: string;
  instanceId?: string;
  selectedNodeId?: string | null;
  selectedEdgeId?: string | null;
  onNodeSelect?(id: string | null): void;
  onEdgeSelect?(id: string | null): void;
  onExpand?(id: string): void;
  expandingNodeId?: string | null;
  relationshipFamilies?: string[] | null;
  onRelationshipFamiliesChange?(families: string[] | null): void;
  fraudRecordIds?: readonly string[];
  investigatedRecordIds?: readonly string[];
  favoriteRecordIds?: readonly string[];
  favoriteEdgeIds?: readonly string[];
  userAddedEdgeIds?: ReadonlySet<string>;
  onAddRelationship?(sourceId: string, targetId: string): void;
}
const W = GRAPH_VIEWPORT.width;
const H = GRAPH_VIEWPORT.height;
const C = { x: W / 2, y: H / 2 };
const MIN_ZOOM = 0.36;
const EMPTY_IDS: readonly string[] = [];
const meta = {
  UNINVESTIGATED: { color: "#255a82", stroke: "#72c5ff" },
  CANDIDATE: { color: "#a33a1d", stroke: "#ff7b42" },
  INVESTIGATED: { color: "#5d7f21", stroke: "#c1e467" },
  FRAUD_CONFIRMED: { color: "#7d2017", stroke: "#ff9b7a" },
  DISCARDED: { color: "#595449", stroke: "#c7b78e" },
} as const;
const familyColors: Record<string, string> = {
  TRANSACTIONAL: "#e58d55",
  DEVICE_OBSERVATION: "#79c6c0",
  SHARED_ATTRIBUTE: "#d3a85e",
  DIRECT_SOURCE: "#938c79",
};
const shortLabel = (label: string) =>
  label.length > 15 ? `${label.slice(0, 13)}…` : label;

const centerPanForWorld = (count: number, centerY = C.y) => {
  const bounds = graphWorldBounds(count);
  return {
    x: C.x - (bounds.minX + bounds.maxX) / 2,
    y: centerY - (bounds.minY + bounds.maxY) / 2,
  };
};

const defaultZoomForGraph = (points: readonly { x: number; y: number }[]) => {
  // Dense graphs are a virtual world, not a poster that must fit in one
  // frame. Start with a readable local window and leave the minimap/pan
  // controls responsible for reaching the rest of the world.
  return points.length > 220 ? 1.2 : 1;
};

const defaultPanForGraph = (
  points: readonly { x: number; y: number }[],
  zoom = defaultZoomForGraph(points),
) => {
  if (!points.length) return { x: 0, y: 0 };
  const minX = Math.min(...points.map((point) => point.x));
  const minY = Math.min(...points.map((point) => point.y));
  const maxY = Math.max(...points.map((point) => point.y));
  // Labels are centered on their node, so the node radius alone is not a
  // sufficient edge margin. Keep the first visible column readable while
  // preserving the virtual-world behaviour for dense graphs.
  const horizontalMargin = 64;
  // Dense rows are laid out in a virtual world. At the board's compressed
  // desktop lane, compact graphs need enough top margin for the first row,
  // while the lower bound must leave room for a hub halo, label and id.
  const verticalMargin =
    points.length > 220
      ? 40
      : points.length > 40
        ? points.length > 120
          ? 52
          : 56
        : points.length > 20
          ? 70
          : 48;
  const lowerContentLimit =
    points.length <= 40
      ? H - 56 - maxY - C.y * (1 - zoom) - maxY * (zoom - 1)
      : 0;
  const horizontalPan = horizontalMargin - C.x * (1 - zoom) - minX * zoom;
  return {
    x: points.length > 220 ? horizontalPan : Math.min(0, horizontalPan),
    y: Math.min(
      0,
      verticalMargin - C.y * (1 - zoom) - minY * zoom,
      lowerContentLimit,
    ),
  };
};

export function GraphViewport({
  graph,
  heading = "Investigation graph",
  instanceId = "graph",
  selectedNodeId = null,
  selectedEdgeId = null,
  onNodeSelect,
  onEdgeSelect,
  relationshipFamilies,
  onRelationshipFamiliesChange,
  fraudRecordIds = EMPTY_IDS,
  investigatedRecordIds = EMPTY_IDS,
  favoriteRecordIds = EMPTY_IDS,
  favoriteEdgeIds = EMPTY_IDS,
  userAddedEdgeIds,
  onAddRelationship,
}: GraphViewProps) {
  const snapshot = useMemo(
    () =>
      toGraphEngineSnapshot(graph, { fraudRecordIds, investigatedRecordIds }),
    [graph, fraudRecordIds, investigatedRecordIds],
  );
  const [positions, setPositions] = useState(
    () => new Map(snapshot.nodes.map((n) => [n.id, { ...n.position }])),
  );
  const [anchors, setAnchors] = useState(
    () => new Map(snapshot.nodes.map((n) => [n.id, { ...n.position }])),
  );
  const [velocities, setVelocities] = useState<
    Map<string, GraphPhysicsVelocity>
  >(new Map());
  const positionsRef = useRef(positions);
  const anchorsRef = useRef(anchors);
  const velocitiesRef = useRef(velocities);
  const [physics, setPhysics] = useState(false);
  const [moving, setMoving] = useState(new Set<string>());
  const [local, setLocal] = useState<string | null>(null);
  const [hover, setHover] = useState<string | null>(null);
  const [families, setFamilies] = useState<string[] | null>(null);
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState(() => defaultPanForGraph([]));
  const [collapsed, setCollapsed] = useState<string[]>([]);
  const [legendOpen, setLegendOpen] = useState(true);
  const [focus, setFocus] = useState(false);
  const [layout, setLayout] = useState("NATIVE");
  const [relateMode, setRelateMode] = useState(false);
  const [relateSource, setRelateSource] = useState<string | null>(null);
  const [dragId, setDragId] = useState<string | null>(null);
  const drag = useRef<{
    id: string;
    x: number;
    y: number;
    original: { x: number; y: number };
    moved: boolean;
  } | null>(null);
  const frame = useRef<number | null>(null);
  const canvasRef = useRef<SVGSVGElement | null>(null);
  const [canvasScaleY, setCanvasScaleY] = useState(1);
  const panStart = useRef<{
    x: number;
    y: number;
    sx: number;
    sy: number;
  } | null>(null);
  const selected = selectedNodeId ?? selectedEdgeId ?? local;
  const activeFamilies =
    relationshipFamilies === undefined ? families : relationshipFamilies;
  const familyOptions = useMemo(
    () => [...new Set(graph.edges.map((e) => e.relationship_family))].sort(),
    [graph.edges],
  );
  const familyEdges = useMemo(
    () =>
      activeFamilies === null
        ? graph.edges
        : graph.edges.filter((e) =>
            activeFamilies.includes(e.relationship_family),
          ),
    [activeFamilies, graph.edges],
  );
  const visibleNodes = useMemo(
    () =>
      snapshot.nodes.filter(
        (n) =>
          !collapsed.includes(n.id) &&
          (!focus ||
            !selected ||
            n.id === selected ||
            snapshot.edges.some(
              (e) =>
                (e.id === selected &&
                  (e.sourceId === n.id || e.targetId === n.id)) ||
                (e.id !== selected &&
                  (e.sourceId === selected || e.targetId === selected) &&
                  (e.sourceId === n.id || e.targetId === n.id)),
            )),
      ),
    [collapsed, focus, selected, snapshot],
  );
  const visibleIds = useMemo(
    () => new Set(visibleNodes.map((n) => n.id)),
    [visibleNodes],
  );
  const visibleEdges = useMemo(
    () =>
      familyEdges.filter(
        (e) =>
          visibleIds.has(e.source_record_id) &&
          visibleIds.has(e.target_record_id),
      ),
    [familyEdges, visibleIds],
  );
  const density =
    visibleNodes.length > 220
      ? "very-dense"
      : visibleNodes.length > 30
        ? "dense"
        : "normal";
  const titleId =
    instanceId === "graph" ? "graph-title" : `graph-title-${instanceId}`;
  const byId = useMemo(
    () => new Map(snapshot.nodes.map((n) => [n.id, n])),
    [snapshot.nodes],
  );
  const edgeRoutes = useMemo(() => {
    const obstacles = visibleNodes.map((node) => ({
      id: node.id,
      point: positions.get(node.id) ?? node.position,
      radius: isHub(node) ? 35 : 22,
    }));
    return new Map(
      visibleEdges.map((edge) => {
        const sourceNode = byId.get(edge.source_record_id);
        const targetNode = byId.get(edge.target_record_id);
        const source = positions.get(edge.source_record_id) ?? sourceNode!.position;
        const target = positions.get(edge.target_record_id) ?? targetNode!.position;
        return [
          edge.relationship_id,
          routeGraphEdge({
            edgeId: edge.relationship_id,
            source,
            target,
            sourceId: edge.source_record_id,
            targetId: edge.target_record_id,
            sourceRadius: sourceNode && isHub(sourceNode) ? 35 : 22,
            targetRadius: targetNode && isHub(targetNode) ? 35 : 22,
            obstacles,
          }),
        ] as const;
      }),
    );
  }, [byId, positions, visibleEdges, visibleNodes]);
  const worldBounds = useMemo(() => graphWorldBounds(snapshot.nodes.length), [snapshot.nodes.length]);
  const selectedEdge = selected
    ? snapshot.edges.find((edge) => edge.id === selected)
    : undefined;
  const stretchY = canvasScaleY > 1.0001;
  const renderScaleY = stretchY ? canvasScaleY : 1;
  const logicalHeight = H / renderScaleY;
  const viewportCenterY = logicalHeight / 2;

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const updateScale = () => {
      const rect = canvas.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) return;
      const horizontalScale = rect.width / W;
      const verticalScale = rect.height / H;
      setCanvasScaleY(horizontalScale / Math.max(verticalScale, 0.0001));
    };
    updateScale();
    if (typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(updateScale);
    observer.observe(canvas);
    return () => observer.disconnect();
  }, []);

  const structureKey = `${snapshot.nodes.map((n) => n.id).join("|")}#${snapshot.edges.length}`;
  const snapshotRef = useRef(snapshot);
  snapshotRef.current = snapshot;
  useEffect(() => {
    // Keep user-moved positions when status or working relations change; only seed new nodes.
    // An expansion changes the deterministic grid's world bounds and can insert
    // nodes into earlier rows. Preserving the old coordinates would mix two
    // coordinate systems and leave the first dense rows clipped or unevenly
    // spaced, so only same-node-set updates retain user positioning.
    const previousCount = positionsRef.current.size;
    const preservePositions =
      previousCount === 0 || snapshotRef.current.nodes.length === previousCount;
    const seed = (old: Map<string, { x: number; y: number }>) =>
      new Map(
        snapshotRef.current.nodes.map((n) => [
          n.id,
          preservePositions ? old.get(n.id) ?? { ...n.position } : { ...n.position },
        ]),
      );
    positionsRef.current = seed(positionsRef.current);
    anchorsRef.current = new Map(positionsRef.current);
    velocitiesRef.current = new Map();
    setPositions(positionsRef.current);
    setAnchors(anchorsRef.current);
    setVelocities(velocitiesRef.current);
    setPhysics(false);
    const points = snapshotRef.current.nodes.map((node) => node.position);
    const nextZoom = defaultZoomForGraph(points);
    setPan(defaultPanForGraph(points, nextZoom));
    setZoom(nextZoom);
  }, [structureKey]);
  useEffect(() => {
    positionsRef.current = positions;
  }, [positions]);
  useEffect(() => {
    anchorsRef.current = anchors;
  }, [anchors]);
  useEffect(() => {
    velocitiesRef.current = velocities;
  }, [velocities]);
  useEffect(() => {
    if (
      !physics ||
      dragId ||
      window.matchMedia?.("(prefers-reduced-motion: reduce)").matches
    )
      return;
    let last = performance.now();
    const tick = (now: number) => {
      const nodes = visibleNodes.map((n) => ({
        id: n.id,
        position: positionsRef.current.get(n.id) ?? n.position,
        anchor: anchorsRef.current.get(n.id) ?? n.position,
      }));
      const edges = visibleEdges.map((e) => ({
        sourceId: e.source_record_id,
        targetId: e.target_record_id,
        idealLength: graphEdgeIdealLength(
          snapshot.edges.find((x) => x.id === e.relationship_id)!,
        ),
      }));
      const world = graphWorldBounds(snapshot.nodes.length);
      const result = stepGraphPhysics(nodes, edges, velocitiesRef.current, {
        dt: Math.min(0.032, Math.max(0.008, (now - last) / 1000)),
        anchorStrength: visibleNodes.length > 80 ? 0.28 : 1.35,
        repulsionRadius: visibleNodes.length > 80 ? 72 : 128,
        repulsionStrength: visibleNodes.length > 80 ? 2.4 : 0.38,
        springStrength: visibleNodes.length > 80 ? 0.08 : 0.42,
        bounds: { minX: world.minX, maxX: world.maxX, minY: world.minY, maxY: world.maxY },
      });
      last = now;
      positionsRef.current = new Map(result.positions);
      velocitiesRef.current = new Map(result.velocities);
      setPositions(positionsRef.current);
      setVelocities(velocitiesRef.current);
      setMoving(new Set(result.movingIds));
      // A settled graph may legitimately remain away from its original anchor
      // after collision separation. Only continue while it is still moving;
      // using maxOffset here kept requestAnimationFrame alive forever.
      if (result.maxSpeed > 0.45 || result.maxDisplacement > 0.05)
        frame.current = requestAnimationFrame(tick);
      else {
        frame.current = null;
        setPhysics(false);
        setMoving(new Set());
      }
    };
    frame.current = requestAnimationFrame(tick);
    return () => {
      if (frame.current !== null) cancelAnimationFrame(frame.current);
      frame.current = null;
    };
  }, [
    dragId,
    physics,
    snapshot.edges,
    visibleEdges,
    visibleNodes,
  ]);
  const fitToNodes = (ids: readonly string[], padding = 100) => {
    const points = ids.map((id) => positions.get(id) ?? byId.get(id)?.position).filter((point): point is { x: number; y: number } => Boolean(point));
    if (!points.length) return;
    const minX = Math.min(...points.map((point) => point.x));
    const maxX = Math.max(...points.map((point) => point.x));
    const minY = Math.min(...points.map((point) => point.y));
    const maxY = Math.max(...points.map((point) => point.y));
    const width = Math.max(120, maxX - minX + padding);
    const height = Math.max(100, maxY - minY + padding);
    const visibleHeight = logicalHeight;
    const nextZoom = Math.min(2.5, Math.max(MIN_ZOOM, Math.min((W - 80) / width, Math.max(120, visibleHeight - 80) / height)));
    setZoom(nextZoom);
    setPan({ x: (C.x - (minX + maxX) / 2) * nextZoom, y: (viewportCenterY - (minY + maxY) / 2) * nextZoom });
  };
  const selectNode = (id: string | null) => {
    setLocal(id);
    onNodeSelect?.(id);
    if (!id) return;
    const node = byId.get(id);
    const point = positions.get(id) ?? node?.position;
    if (!point) return;
    // Selecting a node can follow an edge fit. In a virtual graph that fit may
    // leave the next keyboard target on the canvas boundary. Nudge only as
    // much as necessary to keep the selected halo and label readable while
    // preserving the surrounding graph context.
    const horizontalExtent = (node && isHub(node) ? 35 : 31) + 34;
    const topExtent = (node && isHub(node) ? 35 : 31) + 12;
    const bottomExtent = (node && isHub(node) ? 35 : 31) + 44;
    const safeMargin = 8;
    let nextX = pan.x;
    let nextY = pan.y;
    const left = viewportMinX + safeMargin;
    const right = viewportMinX + viewportWidth - safeMargin;
    const top = viewportMinY + safeMargin;
    const bottom = viewportMinY + viewportHeight - safeMargin;
    if (point.x - horizontalExtent < left)
      nextX += (left - (point.x - horizontalExtent)) * zoom;
    else if (point.x + horizontalExtent > right)
      nextX -= (point.x + horizontalExtent - right) * zoom;
    if (point.y - topExtent < top)
      nextY += (top - (point.y - topExtent)) * zoom;
    else if (point.y + bottomExtent > bottom)
      nextY -= (point.y + bottomExtent - bottom) * zoom;
    if (nextX !== pan.x || nextY !== pan.y) setPan({ x: nextX, y: nextY });
  };
  const selectEdge = (id: string | null) => {
    setLocal(id);
    onEdgeSelect?.(id);
    const edge = id ? snapshot.edges.find((candidate) => candidate.id === id) : undefined;
    // Keep the relationship's two endpoints and one readable context band in
    // the lane. A larger edge-specific margin prevents adjacent virtual rows
    // from grazing the canvas edges after the focus jump.
    if (edge) fitToNodes([edge.sourceId, edge.targetId], 180);
  };
  const clickNode = (id: string) => {
    if (!relateMode) return selectNode(id);
    if (relateSource === null) {
      setRelateSource(id);
      selectNode(id);
    } else if (relateSource !== id) {
      onAddRelationship?.(relateSource, id);
      setRelateSource(null);
      setRelateMode(false);
    }
  };
  const graphRelateStatus = relateMode
    ? relateSource
      ? "Pick a target node to create a working relationship."
      : "Pick a source node to begin a working relationship."
    : "";
  const wake = () => {
    if (!window.matchMedia?.("(prefers-reduced-motion: reduce)").matches)
      setPhysics(true);
  };
  const toggleFamily = (family: string) => {
    const current = activeFamilies === null ? familyOptions : activeFamilies;
    const next =
      activeFamilies === null
        ? [family]
        : current.includes(family)
          ? current.filter((x) => x !== family)
          : [...current, family];
    const value =
      activeFamilies !== null && next.length === familyOptions.length
        ? null
        : next;
    setFamilies(value);
    onRelationshipFamiliesChange?.(value);
  };
  const reset = () => {
    const next = new Map(snapshot.nodes.map((n) => [n.id, { ...n.position }]));
    setPositions(next);
    setAnchors(new Map([...next].map(([id, p]) => [id, { ...p }])));
    setVelocities(new Map());
    setCollapsed([]);
    setFocus(false);
    setFamilies(null);
    onRelationshipFamiliesChange?.(null);
    setLocal(null);
    onNodeSelect?.(null);
    onEdgeSelect?.(null);
    const points = snapshot.nodes.map((node) => node.position);
    const nextZoom = defaultZoomForGraph(points);
    setPan(defaultPanForGraph(points, nextZoom));
    setZoom(nextZoom);
  };
  const applyRadialLayout = () => {
    const next = graphRadialPositions(snapshot.nodes.map((node) => node.id));
    setPositions(next);
    setAnchors(new Map([...next].map(([id, point]) => [id, { ...point }])));
    setVelocities(new Map());
    setPan(centerPanForWorld(snapshot.nodes.length, viewportCenterY));
    setZoom(1);
    setLayout("RADIAL");
    wake();
  };
  const applyGridLayout = () => {
    const next = graphGridPositions(snapshot.nodes.map((node) => node.id));
    setPositions(next);
    setAnchors(new Map([...next].map(([id, point]) => [id, { ...point }])));
    setVelocities(new Map());
    const points = Array.from(next.values());
    const nextZoom = defaultZoomForGraph(points);
    setPan(defaultPanForGraph(points, nextZoom));
    setZoom(nextZoom);
    setLayout("GRID");
    wake();
  };
  const onPanDown = (e: ReactPointerEvent<SVGSVGElement>) => {
    if (e.button !== 0 || (e.target as Element).closest?.(".graph-node, .graph-edge")) return;
    panStart.current = { x: pan.x, y: pan.y, sx: e.clientX, sy: e.clientY };
    e.currentTarget.setPointerCapture?.(e.pointerId);
  };
  const onPanMove = (e: ReactPointerEvent<SVGSVGElement>) => {
    const p = panStart.current;
    if (!p) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const screenScale = rect.width / W;
    setPan({
      x: p.x + (e.clientX - p.sx) / Math.max(screenScale, 0.0001),
      y: p.y + (e.clientY - p.sy) / Math.max(screenScale, 0.0001),
    });
  };
  const onPanUp = () => {
    panStart.current = null;
  };
  const onDragStart = (e: ReactPointerEvent<SVGGElement>, id: string) => {
    e.stopPropagation();
    if (e.button !== 0 || relateMode) return;
    const p = positions.get(id) ?? C;
    drag.current = { id, x: e.clientX, y: e.clientY, original: p, moved: false };
    e.currentTarget.setPointerCapture?.(e.pointerId);
    setDragId(id);
    selectNode(id);
    setPhysics(false);
  };
  const onDragMove = (e: ReactPointerEvent<SVGSVGElement>) => {
    const d = drag.current;
    if (!d) return;
    if (Math.hypot(e.clientX - d.x, e.clientY - d.y) > 2) d.moved = true;
    const rect = e.currentTarget.getBoundingClientRect();
    const screenScale = rect.width / W;
    const next = {
      x: Math.max(
        worldBounds.minX,
        Math.min(
          worldBounds.maxX,
          d.original.x +
            (e.clientX - d.x) / Math.max(screenScale, 0.0001) / zoom,
        ),
      ),
      y: Math.max(
        worldBounds.minY,
        Math.min(
          worldBounds.maxY,
          d.original.y +
            (e.clientY - d.y) / Math.max(screenScale, 0.0001) / zoom,
        ),
      ),
    };
    setPositions((p) => new Map(p).set(d.id, next));
  };
  const onDragEnd = () => {
    const d = drag.current;
    if (d)
      setAnchors((a) =>
        new Map(a).set(d.id, positions.get(d.id) ?? d.original),
      );
    const moved = d?.moved ?? false;
    drag.current = null;
    setDragId(null);
    if (moved) wake();
  };
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const onWheel = (event: WheelEvent) => {
      event.preventDefault();
      const rect = canvas.getBoundingClientRect();
      const rawCursor = {
        x: ((event.clientX - rect.left) / Math.max(rect.width, 1)) * W,
        y: ((event.clientY - rect.top) / Math.max(rect.height, 1)) * H,
      };
      const cursor = {
        x: rawCursor.x,
        y: rawCursor.y / renderScaleY,
      };
      const nextZoom = Math.min(2.5, Math.max(MIN_ZOOM, zoom + (event.deltaY < 0 ? 0.12 : -0.12)));
      const world = {
        x: (cursor.x - pan.x - C.x * (1 - zoom)) / zoom,
        y: (cursor.y - pan.y - viewportCenterY * (1 - zoom)) / zoom,
      };
      setPan({
        x: cursor.x - C.x * (1 - nextZoom) - world.x * nextZoom,
        y: cursor.y - viewportCenterY * (1 - nextZoom) - world.y * nextZoom,
      });
      setZoom(nextZoom);
    };
    canvas.addEventListener("wheel", onWheel, { passive: false });
    return () => canvas.removeEventListener("wheel", onWheel);
  }, [pan, renderScaleY, viewportCenterY, zoom]);
  if (!graph.nodes.length)
    return (
      <section className="graph-panel" aria-labelledby={titleId}>
        <h2 id={titleId}>{heading}</h2>
        <p>No evidence has been revealed.</p>
      </section>
    );
  const hoveredEdge = hover
    ? graph.edges.find((edge) => edge.relationship_id === hover)
    : null;
  const worldWidth = Math.max(1, worldBounds.maxX - worldBounds.minX);
  const worldHeight = Math.max(1, worldBounds.maxY - worldBounds.minY);
  const transformX = pan.x + C.x - C.x * zoom;
  const transformY = pan.y + viewportCenterY - viewportCenterY * zoom;
  const viewportMinX = -transformX / zoom;
  const viewportMinY = -transformY / zoom;
  const viewportWidth = W / zoom;
  const viewportHeight = logicalHeight / zoom;
  const minimapX = (value: number) => 2 + ((value - worldBounds.minX) / worldWidth) * 166;
  const minimapY = (value: number) => 3 + ((value - worldBounds.minY) / worldHeight) * 94;
  const clampMinimapX = (value: number) => Math.max(2, Math.min(168, value));
  const clampMinimapY = (value: number) => Math.max(3, Math.min(97, value));
  const minimapViewportX = clampMinimapX(minimapX(viewportMinX));
  const minimapViewportY = clampMinimapY(minimapY(viewportMinY));
  const minimapViewportWidth = Math.max(1, Math.min(166, (viewportWidth / worldWidth) * 166));
  const minimapViewportHeight = Math.max(1, Math.min(94, (viewportHeight / worldHeight) * 94));
  return (
    <section
      className="graph-panel graph-panel--ready"
      aria-labelledby={titleId}
    >
      <div className="graph-toolbar">
        <div className="graph-toolbar__title">
          <span className="graph-eyebrow">FGA06 / PUBLISHED EVIDENCE</span>
          <h2 id={titleId}>{heading}</h2>
        </div>
        <div className="graph-toolbar__meta">
          <span aria-live="polite">
            {visibleNodes.length} nodes · {visibleEdges.length} rels
          </span>
          {visibleNodes.length > 30 ? (
            <span className="graph-world-status">Virtual world · pan / zoom</span>
          ) : null}
          {graph.partial ? (
            <span
              role="status"
              aria-label={`Partial projection: ${graph.omitted_node_count ?? 0} nodes and ${graph.omitted_edge_count ?? 0} relationships omitted`}
              title={`Partial projection: ${graph.omitted_node_count ?? 0} nodes and ${graph.omitted_edge_count ?? 0} relationships omitted`}
            >
              Partial · {graph.omitted_node_count ?? 0}n · {graph.omitted_edge_count ?? 0}r omitted
            </span>
          ) : null}
          {graphRelateStatus ? <span className="graph-relate-status" role="status">{graphRelateStatus}</span> : null}
        </div>
        <div className="graph-toolbar__actions">
          <button
            type="button"
            onClick={() => fitToNodes(visibleNodes.map((node) => node.id))}
          >
            Fit graph
          </button>
          <button
            type="button"
            disabled={!selected}
            onClick={() => {
              if (selected) {
                const ids = snapshot.edges.filter((edge) => edge.sourceId === selected || edge.targetId === selected).flatMap((edge) => [edge.sourceId, edge.targetId]);
                fitToNodes([...new Set([selected, ...ids])]);
              }
            }}
          >
            Fit selection
          </button>
          <button type="button" onClick={reset}>
            Reset view
          </button>
        </div>
      </div>
      <div className="graph-controls" aria-label="Graph controls">
        <button
          type="button"
          onClick={() => setZoom((z) => Math.min(2.5, z + 0.12))}
          aria-label="Zoom in"
        >
          +
        </button>
        <button
          type="button"
          onClick={() => setZoom((z) => Math.max(MIN_ZOOM, z - 0.12))}
          aria-label="Zoom out"
        >
          −
        </button>
        <button
          type="button"
          onClick={() => setPan((p) => ({ ...p, x: p.x - 35 }))}
          aria-label="Pan left"
        >
          ←
        </button>
        <button
          type="button"
          onClick={() => setPan((p) => ({ ...p, x: p.x + 35 }))}
          aria-label="Pan right"
        >
          →
        </button>
        <button
          type="button"
          onClick={() => {
            setLayout("NATIVE");
            reset();
          }}
          aria-pressed={layout === "NATIVE"}
        >
          Native layout
        </button>
        <button
          type="button"
          onClick={applyGridLayout}
          aria-pressed={layout === "GRID"}
        >
          Grid layout
        </button>
        <button
          type="button"
          onClick={() => {
            applyRadialLayout();
          }}
          aria-pressed={layout === "RADIAL"}
        >
          Circle layout
        </button>
        {onAddRelationship ? (
          <button
            type="button"
            aria-pressed={relateMode}
            onClick={() => {
              setRelateMode((v) => !v);
              setRelateSource(null);
            }}
          >
            {relateMode
              ? relateSource
                ? "Pick target node"
                : "Pick source node"
              : "Relate nodes"}
          </button>
        ) : null}
        <button
          type="button"
          onClick={() => setFocus((v) => !v)}
          aria-pressed={focus}
          disabled={!selected}
        >
          {focus ? "Show all nodes" : "Focus selection"}
        </button>
        <div
          className="graph-family-filters"
          role="group"
          aria-label="Relationship families"
        >
          {familyOptions.map((family) => (
            <button
              key={family}
              type="button"
              aria-pressed={
                activeFamilies === null || activeFamilies.includes(family)
              }
              onClick={() => toggleFamily(family)}
            >
              {family.replaceAll("_", " ")}
            </button>
          ))}
        </div>
      </div>
      <svg
        className={`graph-canvas graph-canvas--${density}`}
        ref={canvasRef}
        data-testid="graph-canvas"
        role="application"
        aria-label={`${visibleNodes.length} nodes in current graph view`}
        viewBox={`0 0 ${W} ${H}`}
        preserveAspectRatio={stretchY ? "none" : "xMidYMid meet"}
        onPointerDown={onPanDown}
        onPointerMove={(e) => {
          onPanMove(e);
          onDragMove(e);
        }}
        onPointerUp={() => {
          onPanUp();
          onDragEnd();
        }}
        onPointerCancel={() => {
          onPanUp();
          onDragEnd();
        }}
      >
        <defs>
          <marker
            id="graph-arrow"
            markerWidth="7"
            markerHeight="7"
            refX="6"
            refY="3.5"
            orient="auto"
          >
            <path d="M0,0 L7,3.5 L0,7 z" fill="#b8ae95" />
          </marker>
        </defs>
        <rect
          className="graph-background"
          x="0"
          y="0"
          width={W}
          height={H}
          fill="#050706"
          opacity=".98"
        />
        <g transform={`scale(1 ${renderScaleY})`}>
          <g className="graph-rings" aria-hidden="true">
            <circle cx={C.x} cy={viewportCenterY} r="95" />
            <circle cx={C.x} cy={viewportCenterY} r="190" />
            <circle cx={C.x} cy={viewportCenterY} r="285" />
            <circle cx={C.x} cy={viewportCenterY} r="380" />
          </g>
          <g
            data-testid="graph-transform"
            transform={`translate(${pan.x + C.x - C.x * zoom} ${pan.y + viewportCenterY - viewportCenterY * zoom}) scale(${zoom})`}
          >
          {visibleEdges.map((edge) => {
            const route = edgeRoutes.get(edge.relationship_id);
            if (!route) return null;
            const active =
              selected === edge.relationship_id ||
              hover === edge.relationship_id;
            const connected =
              selected &&
              (edge.source_record_id === selected ||
                edge.target_record_id === selected);
            return (
              <g key={edge.relationship_id}>
                <g
                  data-edge-id={edge.relationship_id}
                  className={`graph-edge graph-edge--confidence-${snapshot.edges.find((item) => item.id === edge.relationship_id)?.confidence ?? "medium"}${route.routed ? " graph-edge--routed" : ""}${active ? " graph-edge--active" : ""}${selected && !connected && !active ? " dimmed" : ""}${favoriteEdgeIds.includes(edge.relationship_id) ? " graph-edge--favorite" : ""}`}
                  role="button"
                  tabIndex={0}
                  aria-label={`${edge.relationship_type}, ${edge.relationship_id}`}
                  aria-pressed={active}
                  onMouseEnter={() => setHover(edge.relationship_id)}
                  onMouseLeave={() => setHover(null)}
                  onClick={() => selectEdge(edge.relationship_id)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      selectEdge(edge.relationship_id);
                    }
                  }}
                >
                  <circle
                    className="graph-edge-hit-target"
                    cx={route.midpoint.x}
                    cy={route.midpoint.y}
                    r="8"
                    fill="transparent"
                    style={{ pointerEvents: "all" }}
                  />
                  <path
                    className="graph-edge-hit"
                    d={route.path}
                  />
                  <path
                    className="graph-edge-visible"
                    d={route.path}
                    stroke={
                      familyColors[edge.relationship_family] ??
                      GRAPH_RELATIONSHIP_TOKENS.DEFAULT.stroke
                    }
                    strokeWidth={active ? 5 : 3}
                    markerEnd={edge.directed ? "url(#graph-arrow)" : undefined}
                    strokeDasharray={
                      userAddedEdgeIds?.has(edge.relationship_id)
                        ? "10 8"
                        : snapshot.edges.find((item) => item.id === edge.relationship_id)?.confidence === "low"
                          ? "3 6"
                          : snapshot.edges.find((item) => item.id === edge.relationship_id)?.confidence === "medium"
                            ? "8 5"
                            : edge.relationship_family === "SHARED_ATTRIBUTE"
                              ? "8 5"
                              : undefined
                    }
                  />
                </g>
                {active ? (
                  <text
                    className="graph-edge-label"
                    pointerEvents="none"
                    x={route.midpoint.x}
                    y={route.midpoint.y - 10}
                  >
                    {edge.relationship_type}
                  </text>
                ) : null}
              </g>
            );
          })}
          {visibleNodes.map((node) => {
            const p = positions.get(node.id) ?? node.position;
            const colors = meta[node.status];
            const active = selected === node.id;
            const connected =
              !selected ||
              active ||
              (selectedEdge
                ? selectedEdge.sourceId === node.id || selectedEdge.targetId === node.id
                : snapshot.edges.some(
                    (e) =>
                      (e.sourceId === selected || e.targetId === selected) &&
                      (e.sourceId === node.id || e.targetId === node.id),
                  ));
            const hub = isHub(node);
            const r = hub ? 35 : active ? 31 : 22;
            const labelFitsViewport =
              p.x - (r + 34) >= viewportMinX &&
              p.x + (r + 34) <= viewportMinX + viewportWidth &&
              p.y - (r + 14) >= viewportMinY &&
              p.y + r + 44 <= viewportMinY + viewportHeight;
            const show =
              visibleNodes.length <= 30 ||
              active ||
              hover === node.id ||
              (density === "dense" && zoom >= 1 && labelFitsViewport);
            const showId = show;
            return (
              <g
                key={node.id}
                className={`graph-node${relateSource === node.id ? " relate-source" : ""}${active ? " graph-node--selected selected" : ""}${moving.has(node.id) ? " moving" : ""}${!connected ? " dimmed" : ""}${favoriteRecordIds.includes(node.id) ? " graph-node--favorite" : ""}${hub ? " graph-node--hub" : ""}`}
                data-node-id={node.id}
                role="button"
                tabIndex={0}
                aria-label={`${node.label}, ${node.id}`}
                aria-description={`${node.recordType}, ${node.status.replaceAll("_", " ")}`}
                aria-pressed={active}
                transform={`translate(${p.x} ${p.y})`}
                onMouseEnter={() => setHover(node.id)}
                onMouseLeave={() => setHover(null)}
                onClick={(e) => {
                  e.stopPropagation();
                  clickNode(node.id);
                }}
                onPointerDown={(e) => onDragStart(e, node.id)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    clickNode(node.id);
                  }
                  if (
                    [
                      "ArrowUp",
                      "ArrowDown",
                      "ArrowLeft",
                      "ArrowRight",
                    ].includes(e.key)
                  ) {
                    e.preventDefault();
                    const d =
                      e.key === "ArrowUp"
                        ? { x: 0, y: -10 }
                        : e.key === "ArrowDown"
                          ? { x: 0, y: 10 }
                          : e.key === "ArrowLeft"
                            ? { x: -10, y: 0 }
                            : { x: 10, y: 0 };
                    const next = {
                      x: Math.max(worldBounds.minX, Math.min(worldBounds.maxX, p.x + d.x)),
                      y: Math.max(worldBounds.minY, Math.min(worldBounds.maxY, p.y + d.y)),
                    };
                    setPositions((current) =>
                      new Map(current).set(node.id, next),
                    );
                    setAnchors((current) =>
                      new Map(current).set(node.id, next),
                    );
                  }
                }}
              >
                <circle className="graph-node-halo" r={r + 12} stroke={colors.stroke} />
                <circle
                  className="graph-node-ring"
                  r={r + 4}
                  stroke={colors.stroke}
                />
                <circle
                  className="graph-node-dot"
                  r={r}
                  fill={colors.color}
                  stroke={active ? "#fff1bd" : colors.stroke}
                  strokeWidth={active ? 5 : hub ? 4 : 3}
                  strokeDasharray={
                    node.status === "CANDIDATE"
                      ? "8 5"
                      : node.status === "DISCARDED"
                        ? "2 5"
                        : undefined
                  }
                />
                {favoriteRecordIds.includes(node.id) ? <text className="graph-node-favorite-mark" y={-(r + 10)} aria-hidden="true">★</text> : null}
                <text className="graph-node-glyph" y="6">
                  {node.icon}
                </text>
                <text
                  className={`graph-node-label${show ? "" : " hidden-label"}`}
                  opacity={show ? 1 : 0}
                  style={{ display: show ? undefined : "none" }}
                  y={r + 22}
                >
                  {shortLabel(node.label)}
                </text>
                <text
                  className="graph-node-id"
                  y={r + 34}
                  opacity={showId ? (active ? 1 : 0.7) : 0}
                  style={{ display: showId ? undefined : "none" }}
                >
                  {node.id}
                </text>
              </g>
            );
          })}
          </g>
        </g>
      </svg>
      {visibleEdges.length === 0 && visibleNodes.length === 0 ? (
        <div className="graph-empty-hint" role="status">
          <strong>Aún no hay relaciones visibles.</strong>
          <span>Pregunta al intérprete para revelar conexiones y construir el hilo del caso.</span>
        </div>
      ) : null}
      <div className="graph-inspector" aria-live="polite">
        <strong>
          {hoveredEdge?.relationship_type ??
            (selected &&
              graph.nodes.find((n) => n.record_id === selected)?.label) ??
            "Hover or select a node / edge"}
        </strong>
        <span>FGA06 contextual inspection</span>
      </div>
      <div className={`graph-legend${legendOpen ? " is-open" : " is-collapsed"}`}>
        <button
          type="button"
          className="graph-legend__toggle"
          aria-label={legendOpen ? "Collapse graph legend" : "Expand graph legend"}
          aria-expanded={legendOpen}
          onClick={() => setLegendOpen((open) => !open)}
        >
          Legend
        </button>
        {legendOpen ? (
          <div
            className="graph-legend__items"
            aria-label="Graph visual legend"
            tabIndex={0}
          >
            <span>
              <i className="legend-swatch legend-swatch--fraud" />
              Fraud candidate
            </span>
            <span>
              <i className="legend-swatch legend-swatch--investigated" />
              Investigated
            </span>
            <span>
              <i className="legend-swatch legend-swatch--new" />
              Uninvestigated
            </span>
            <span>
              <i className="legend-line legend-line--direct" />
              Published relationship
            </span>
            <span>
              <i className="legend-line legend-line--working" />
              Working relationship
            </span>
          </div>
        ) : null}
      </div>
      <section
        className="graph-semantic"
        aria-labelledby={`${titleId}-semantic`}
      >
        <h3 id={`${titleId}-semantic`}>Semantic evidence list</h3>
        <div>
          {visibleNodes.map((node) => (
            <button
              key={node.id}
              type="button"
              onClick={() => selectNode(node.id)}
            >
              {node.icon} {node.label} ({node.id})
            </button>
          ))}
        </div>
      </section>
      <div
        className="graph-node-actions"
        aria-label="Graph node visibility actions"
      >
        {visibleNodes.map((node) => (
          <button
            key={node.id}
            type="button"
            aria-label={`Collapse ${node.label}`}
            onClick={() => {
              setCollapsed((c) => [...c, node.id]);
              if (selected === node.id) selectNode(null);
            }}
          >
            Collapse {shortLabel(node.label)}
          </button>
        ))}
        {collapsed.map((id) => {
          const node = snapshot.nodes.find((item) => item.id === id);
          return node ? (
            <button
              key={id}
              type="button"
              aria-label={`Restore ${node.label}`}
              onClick={() =>
                setCollapsed((c) => c.filter((item) => item !== id))
              }
            >
              Restore {shortLabel(node.label)}
            </button>
          ) : null;
        })}
      </div>
      <svg
        className="graph-minimap"
        viewBox="0 0 170 100"
        role="img"
        aria-label="Graph minimap"
      >
        <rect x="1" y="1" width="168" height="98" rx="4" />
        <rect
          className="graph-minimap__viewport"
          data-testid="graph-minimap-viewport"
          x={minimapViewportX}
          y={minimapViewportY}
          width={minimapViewportWidth}
          height={minimapViewportHeight}
          rx="2"
        />
        {visibleNodes.map((node) => {
          const p = positions.get(node.id) ?? node.position;
          return (
            <circle
              key={node.id}
              cx={clampMinimapX(minimapX(p.x))}
              cy={clampMinimapY(minimapY(p.y))}
              r="2.5"
              className={selected === node.id ? "is-selected" : ""}
            />
          );
        })}
      </svg>
    </section>
  );
}
