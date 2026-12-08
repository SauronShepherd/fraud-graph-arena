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
  graphEdgeIdealLength,
  isHub,
  toGraphEngineSnapshot,
} from "./graphPresentation";
import { GRAPH_RELATIONSHIP_TOKENS } from "./graphTokens";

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
const W = 1120;
const H = 620;
const C = { x: W / 2, y: H / 2 };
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
  label.length > 23 ? `${label.slice(0, 21)}…` : label;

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
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [collapsed, setCollapsed] = useState<string[]>([]);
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
  } | null>(null);
  const frame = useRef<number | null>(null);
  const canvasRef = useRef<SVGSVGElement | null>(null);
  const nodeElementsRef = useRef(new Map<string, SVGGElement>());
  const edgeElementsRef = useRef(new Map<string, SVGGElement>());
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
  const byId = new Map(snapshot.nodes.map((n) => [n.id, n]));
  const edgeById = useMemo(
    () => new Map(snapshot.edges.map((edge) => [edge.id, edge])),
    [snapshot.edges],
  );
  const confidenceById = useMemo(
    () => new Map(snapshot.edges.map((edge) => [edge.id, edge.confidence])),
    [snapshot.edges],
  );
  const edgeByIdRef = useRef(edgeById);
  edgeByIdRef.current = edgeById;

  const applyDomPositions = (next: ReadonlyMap<string, { x: number; y: number }>, movingIds?: ReadonlySet<string>) => {
    nodeElementsRef.current.forEach((element, id) => {
      const point = next.get(id);
      if (point) element.setAttribute("transform", `translate(${point.x} ${point.y})`);
      element.classList.toggle("moving", movingIds?.has(id) ?? false);
    });
    edgeElementsRef.current.forEach((element, id) => {
      const edge = edgeByIdRef.current.get(id);
      if (!edge) return;
      const source = next.get(edge.sourceId);
      const target = next.get(edge.targetId);
      if (!source || !target) return;
      element.querySelectorAll("line").forEach((line) => {
        line.setAttribute("x1", String(source.x));
        line.setAttribute("y1", String(source.y));
        line.setAttribute("x2", String(target.x));
        line.setAttribute("y2", String(target.y));
      });
      const label = element.querySelector("text");
      if (label) {
        label.setAttribute("x", String((source.x + target.x) / 2));
        label.setAttribute("y", String((source.y + target.y) / 2 - 10));
      }
    });
  };

  const structureKey = `${snapshot.nodes.map((n) => n.id).join("|")}#${snapshot.edges.length}`;
  const snapshotRef = useRef(snapshot);
  snapshotRef.current = snapshot;
  useEffect(() => {
    // Keep user-moved positions when status or working relations change; only seed new nodes.
    const seed = (old: Map<string, { x: number; y: number }>) =>
      new Map(
        snapshotRef.current.nodes.map((n) => [n.id, old.get(n.id) ?? { ...n.position }]),
      );
    positionsRef.current = seed(positionsRef.current);
    anchorsRef.current = new Map(positionsRef.current);
    velocitiesRef.current = new Map();
    setPositions(positionsRef.current);
    setAnchors(anchorsRef.current);
    setVelocities(velocitiesRef.current);
    setPhysics(false);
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
        idealLength: graphEdgeIdealLength(edgeByIdRef.current.get(e.relationship_id)!),
      }));
      const result = stepGraphPhysics(nodes, edges, velocitiesRef.current, {
        dt: Math.min(0.032, Math.max(0.008, (now - last) / 1000)),
        bounds: { minX: 38, maxX: 1082, minY: 38, maxY: 582 },
      });
      last = now;
      positionsRef.current = new Map(result.positions);
      velocitiesRef.current = new Map(result.velocities);
      applyDomPositions(positionsRef.current, result.movingIds);
      if (result.maxSpeed > 0.45 || result.maxOffset > 0.5)
        frame.current = requestAnimationFrame(tick);
      else {
        frame.current = null;
        setPositions(new Map(positionsRef.current));
        setVelocities(new Map(velocitiesRef.current));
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
    visibleEdges,
    visibleNodes,
  ]);
  const selectNode = (id: string | null) => {
    setLocal(id);
    onNodeSelect?.(id);
  };
  const selectEdge = (id: string | null) => {
    setLocal(id);
    onEdgeSelect?.(id);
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
  const commitLayout = (next: Map<string, { x: number; y: number }>, nextLayout?: string) => {
    positionsRef.current = next;
    anchorsRef.current = new Map([...next].map(([id, point]) => [id, { ...point }]));
    velocitiesRef.current = new Map();
    applyDomPositions(next);
    setPositions(next);
    setAnchors(anchorsRef.current);
    setVelocities(new Map());
    setMoving(new Set());
    setPhysics(false);
    if (nextLayout) setLayout(nextLayout);
  };
  const reset = () => {
    const next = new Map(snapshot.nodes.map((n) => [n.id, { ...n.position }]));
    commitLayout(next, "NATIVE");
    setCollapsed([]);
    setFocus(false);
    setFamilies(null);
    onRelationshipFamiliesChange?.(null);
    setLocal(null);
    onNodeSelect?.(null);
    onEdgeSelect?.(null);
    setPan({ x: 0, y: 0 });
    setZoom(1);
  };
  const fitToNodes = (ids: readonly string[]) => {
    const points = ids.map((id) => positions.get(id) ?? byId.get(id)?.position).filter((point): point is { x: number; y: number } => Boolean(point));
    if (!points.length) return;
    const minX = Math.min(...points.map((point) => point.x));
    const maxX = Math.max(...points.map((point) => point.x));
    const minY = Math.min(...points.map((point) => point.y));
    const maxY = Math.max(...points.map((point) => point.y));
    const width = Math.max(120, maxX - minX + 100);
    const height = Math.max(100, maxY - minY + 100);
    const nextZoom = Math.min(2.5, Math.max(0.6, Math.min((W - 80) / width, (H - 80) / height)));
    setZoom(nextZoom);
    setPan({ x: (C.x - (minX + maxX) / 2) * nextZoom, y: (C.y - (minY + maxY) / 2) * nextZoom });
  };
  const applyRadialLayout = () => {
    const next = new Map(
      snapshot.nodes.map((node, index) => {
        if (index === 0) return [node.id, { x: C.x, y: C.y }] as const;
        const count = Math.max(snapshot.nodes.length - 1, 1);
        const angle = ((index - 1) / count) * Math.PI * 2 - Math.PI / 2;
        return [
          node.id,
          { x: C.x + Math.cos(angle) * 230, y: C.y + Math.sin(angle) * 170 },
        ] as const;
      }),
    );
    commitLayout(next, "RADIAL");
    wake();
  };
  const applyGridLayout = () => {
    const columns = Math.max(1, Math.ceil(Math.sqrt(snapshot.nodes.length)));
    const rows = Math.max(1, Math.ceil(snapshot.nodes.length / columns));
    const cellWidth = 980 / columns;
    const cellHeight = 500 / rows;
    const next = new Map(
      snapshot.nodes.map((node, index) => {
        const column = index % columns;
        const row = Math.floor(index / columns);
        return [node.id, { x: 70 + cellWidth * (column + 0.5), y: 60 + cellHeight * (row + 0.5) }] as const;
      }),
    );
    commitLayout(next, "GRID");
    wake();
  };
  const onPanDown = (e: ReactPointerEvent<SVGSVGElement>) => {
    if (e.button !== 0 || (e.target as Element).closest?.(".graph-node, .graph-edge")) return;
    panStart.current = { x: pan.x, y: pan.y, sx: e.clientX, sy: e.clientY };
    e.currentTarget.setPointerCapture?.(e.pointerId);
  };
  const onPanMove = (e: ReactPointerEvent<SVGSVGElement>) => {
    const p = panStart.current;
    if (p) setPan({ x: p.x + e.clientX - p.sx, y: p.y + e.clientY - p.sy });
  };
  const onPanUp = () => {
    panStart.current = null;
  };
  const onDragStart = (e: ReactPointerEvent<SVGGElement>, id: string) => {
    e.stopPropagation();
    if (e.button !== 0 || relateMode) return;
    const p = positions.get(id) ?? C;
    drag.current = { id, x: e.clientX, y: e.clientY, original: p };
    e.currentTarget.setPointerCapture?.(e.pointerId);
    setDragId(id);
    selectNode(id);
    setPhysics(false);
  };
  const onDragMove = (e: ReactPointerEvent<SVGSVGElement>) => {
    const d = drag.current;
    if (!d) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const next = {
      x: Math.max(
        38,
        Math.min(
          1082,
          d.original.x +
            ((e.clientX - d.x) * W) / Math.max(rect.width, 1) / zoom,
        ),
      ),
      y: Math.max(
        38,
        Math.min(
          582,
          d.original.y +
            ((e.clientY - d.y) * H) / Math.max(rect.height, 1) / zoom,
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
    const moved = drag.current !== null;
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
      const cursor = {
        x: ((event.clientX - rect.left) / Math.max(rect.width, 1)) * W,
        y: ((event.clientY - rect.top) / Math.max(rect.height, 1)) * H,
      };
      const nextZoom = Math.min(2.5, Math.max(0.6, zoom + (event.deltaY < 0 ? 0.12 : -0.12)));
      const world = {
        x: (cursor.x - pan.x - C.x * (1 - zoom)) / zoom,
        y: (cursor.y - pan.y - C.y * (1 - zoom)) / zoom,
      };
      setPan({
        x: cursor.x - C.x * (1 - nextZoom) - world.x * nextZoom,
        y: cursor.y - C.y * (1 - nextZoom) - world.y * nextZoom,
      });
      setZoom(nextZoom);
    };
    canvas.addEventListener("wheel", onWheel, { passive: false });
    return () => canvas.removeEventListener("wheel", onWheel);
  }, [pan, zoom]);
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
  return (
    <section
      className="graph-panel graph-panel--ready"
      aria-labelledby={titleId}
    >
      <div className="graph-toolbar">
        <div>
          <span className="graph-eyebrow">FGA06 / PUBLISHED EVIDENCE</span>
          <h2 id={titleId}>{heading}</h2>
        </div>
        <span aria-live="polite">
          {visibleNodes.length} visible nodes · {visibleEdges.length} visible
          relationships
        </span>
        {graph.partial ? (
          <span role="status">
            Partial view · {graph.omitted_node_count ?? 0} nodes and{" "}
            {graph.omitted_edge_count ?? 0} relationships omitted
          </span>
        ) : null}
        {graphRelateStatus ? <span className="graph-relate-status" role="status">{graphRelateStatus}</span> : null}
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
          onClick={() => setZoom((z) => Math.max(0.6, z - 0.12))}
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
        <g className="graph-rings" aria-hidden="true">
          <circle cx={C.x} cy={C.y} r="95" />
          <circle cx={C.x} cy={C.y} r="190" />
          <circle cx={C.x} cy={C.y} r="285" />
          <circle cx={C.x} cy={C.y} r="380" />
        </g>
        <g
          data-testid="graph-transform"
          transform={`translate(${pan.x + C.x - C.x * zoom} ${pan.y + C.y - C.y * zoom}) scale(${zoom})`}
        >
          {visibleEdges.map((edge) => {
            const a =
              positions.get(edge.source_record_id) ??
              byId.get(edge.source_record_id)!.position;
            const b =
              positions.get(edge.target_record_id) ??
              byId.get(edge.target_record_id)!.position;
            const active =
              selected === edge.relationship_id ||
              hover === edge.relationship_id;
            const connected =
              selected &&
              (edge.source_record_id === selected ||
                edge.target_record_id === selected);
            return (
              <g
                key={edge.relationship_id}
                ref={(element) => {
                  if (element) edgeElementsRef.current.set(edge.relationship_id, element);
                  else edgeElementsRef.current.delete(edge.relationship_id);
                }}
                data-edge-id={edge.relationship_id}
                className={`graph-edge graph-edge--confidence-${confidenceById.get(edge.relationship_id) ?? "medium"}${active ? " graph-edge--active" : ""}${selected && !connected && !active ? " dimmed" : ""}${favoriteEdgeIds.includes(edge.relationship_id) ? " graph-edge--favorite" : ""}`}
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
                <line
                  className="graph-edge-hit"
                  x1={a.x}
                  y1={a.y}
                  x2={b.x}
                  y2={b.y}
                />
                <line
                  x1={a.x}
                  y1={a.y}
                  x2={b.x}
                  y2={b.y}
                  stroke={
                    familyColors[edge.relationship_family] ??
                    GRAPH_RELATIONSHIP_TOKENS.DEFAULT.stroke
                  }
                  strokeWidth={active ? 5 : 3}
                  markerEnd={edge.directed ? "url(#graph-arrow)" : undefined}
                  strokeDasharray={
                    userAddedEdgeIds?.has(edge.relationship_id)
                      ? "10 8"
                      : confidenceById.get(edge.relationship_id) === "low"
                        ? "3 6"
                        : confidenceById.get(edge.relationship_id) === "medium"
                          ? "8 5"
                      : edge.relationship_family === "SHARED_ATTRIBUTE"
                        ? "8 5"
                        : undefined
                  }
                />
                {active ? (
                  <text
                    className="graph-edge-label"
                    x={(a.x + b.x) / 2}
                    y={(a.y + b.y) / 2 - 10}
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
              snapshot.edges.some(
                (e) =>
                  (e.sourceId === selected || e.targetId === selected) &&
                  (e.sourceId === node.id || e.targetId === node.id),
              );
            const hub = isHub(node);
            const r = hub ? 35 : active ? 31 : 22;
            const show =
              visibleNodes.length <= 8 || active || hover === node.id || hub;
            return (
              <g
                key={node.id}
                ref={(element) => {
                  if (element) nodeElementsRef.current.set(node.id, element);
                  else nodeElementsRef.current.delete(node.id);
                }}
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
                      x: Math.max(38, Math.min(1082, p.x + d.x)),
                      y: Math.max(38, Math.min(582, p.y + d.y)),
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
                  y={r + 22}
                >
                  {shortLabel(node.label)}
                </text>
                <text
                  className="graph-node-id"
                  y={r + 34}
                  opacity={active ? 1 : 0.45}
                >
                  {node.id}
                </text>
              </g>
            );
          })}
        </g>
      </svg>
      <div className="graph-inspector" aria-live="polite">
        <strong>
          {hoveredEdge?.relationship_type ??
            (selected &&
              graph.nodes.find((n) => n.record_id === selected)?.label) ??
            "Hover or select a node / edge"}
        </strong>
        <span>FGA06 contextual inspection</span>
      </div>
      <div className="graph-legend" aria-label="Graph visual legend">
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
      </div>
      <section
        className="graph-semantic"
        aria-labelledby={`${titleId}-semantic`}
      >
        <span id={`${titleId}-semantic`}>Semantic evidence list</span>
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
        {visibleNodes.map((node) => {
          const p = positions.get(node.id) ?? node.position;
          return (
            <circle
              key={node.id}
              cx={(p.x / W) * 166 + 2}
              cy={(p.y / H) * 94 + 3}
              r="2.5"
              className={selected === node.id ? "is-selected" : ""}
            />
          );
        })}
      </svg>
    </section>
  );
}
