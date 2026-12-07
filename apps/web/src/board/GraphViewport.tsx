import { useMemo, useRef, useState, type PointerEvent as ReactPointerEvent } from "react";
import type { Graph, GraphEdge, GraphNode } from "../api/contracts";
import { GRAPH_NODE_TOKENS, GRAPH_RELATIONSHIP_TOKENS } from "./graphTokens";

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
}

type LayoutMode = "RADIAL" | "GRID";
type PositionedNode = { node: GraphNode; x: number; y: number };
type PanGesture = { pointerId: number; startX: number; startY: number; panX: number; panY: number; moved: boolean };

const VIEW_WIDTH = 900;
const VIEW_HEIGHT = 560;
const CENTER_X = VIEW_WIDTH / 2;
const CENTER_Y = VIEW_HEIGHT / 2;

function nodeToken(node: GraphNode) {
  return GRAPH_NODE_TOKENS[node.record_type as keyof typeof GRAPH_NODE_TOKENS] ?? GRAPH_NODE_TOKENS.DEFAULT;
}

function relationshipToken(edge: GraphEdge) {
  return GRAPH_RELATIONSHIP_TOKENS[edge.relationship_family as keyof typeof GRAPH_RELATIONSHIP_TOKENS] ?? GRAPH_RELATIONSHIP_TOKENS.DEFAULT;
}

function glyphFor(recordType: string): string {
  if (recordType.includes("PERSON")) return "●";
  if (recordType.includes("ORGANIZATION")) return "▦";
  if (recordType.includes("DEVICE")) return "⌁";
  if (recordType.includes("ADDRESS")) return "⌂";
  if (recordType.includes("ACCOUNT") || recordType.includes("CASH")) return "◇";
  if (recordType.includes("EVENT")) return "◷";
  if (recordType.includes("DOCUMENT") || recordType.includes("MESSAGE")) return "▤";
  return "○";
}

function shortLabel(label: string): string {
  return label.length > 23 ? `${label.slice(0, 21)}…` : label;
}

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
}: GraphViewProps) {
  const [localSelection, setLocalSelection] = useState<string | null>(null);
  const [hoveredId, setHoveredId] = useState<string | null>(null);
  const [families, setFamilies] = useState<string[] | null>(null);
  const [layout, setLayout] = useState<LayoutMode>("RADIAL");
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 0, y: 0 });
  const [collapsed, setCollapsed] = useState<string[]>([]);
  const [focusMode, setFocusMode] = useState(false);
  const gesture = useRef<PanGesture | null>(null);
  const suppressBackgroundClick = useRef(false);

  const selected = selectedNodeId ?? selectedEdgeId ?? localSelection;
  const selectedEdge = graph.edges.find((edge) => edge.relationship_id === selected);
  const selectedNode = graph.nodes.find((node) => node.record_id === selected);
  const focusNodeIds = new Set(selectedEdge ? [selectedEdge.source_record_id, selectedEdge.target_record_id] : [selected ?? ""]);
  const activeFamilies = relationshipFamilies === undefined ? families : relationshipFamilies;
  const familyOptions = useMemo(() => [...new Set(graph.edges.map((edge) => edge.relationship_family))].sort(), [graph.edges]);
  const familyEdges = useMemo(() => activeFamilies === null ? graph.edges : graph.edges.filter((edge) => activeFamilies.includes(edge.relationship_family)), [activeFamilies, graph.edges]);
  const visibleNodes = useMemo(() => graph.nodes.filter((node) => {
    if (collapsed.includes(node.record_id)) return false;
    if (!focusMode || !selected) return true;
    return focusNodeIds.has(node.record_id) || familyEdges.some((edge) =>
      (focusNodeIds.has(edge.source_record_id) && edge.target_record_id === node.record_id)
      || (focusNodeIds.has(edge.target_record_id) && edge.source_record_id === node.record_id));
  }), [collapsed, familyEdges, focusMode, graph.nodes, selected]);
  const visibleNodeIds = useMemo(() => new Set(visibleNodes.map((node) => node.record_id)), [visibleNodes]);
  const visibleEdges = useMemo(() => familyEdges.filter((edge) => visibleNodeIds.has(edge.source_record_id) && visibleNodeIds.has(edge.target_record_id)), [familyEdges, visibleNodeIds]);
  const canvasDensity = visibleNodes.length > 220 ? "very-dense" : visibleNodes.length > 30 ? "dense" : "normal";

  const positions = useMemo<PositionedNode[]>(() => {
    if (!visibleNodes.length) return [];
    if (layout === "GRID") {
      const columns = Math.min(12, Math.max(4, Math.ceil(Math.sqrt(visibleNodes.length * 1.65))));
      const rows = Math.max(1, Math.ceil(visibleNodes.length / columns));
      return visibleNodes.map((node, index) => ({
        node,
        x: 75 + (index % columns) * ((VIEW_WIDTH - 150) / Math.max(columns - 1, 1)),
        y: 75 + Math.floor(index / columns) * ((VIEW_HEIGHT - 150) / Math.max(rows - 1, 1)),
      }));
    }
    const centerFirst = visibleNodes.length > 4;
    return visibleNodes.map((node, index) => {
      if (centerFirst && index === 0) return { node, x: CENTER_X, y: CENTER_Y };
      const ringIndex = centerFirst ? index - 1 : index;
      const count = Math.max(visibleNodes.length - (centerFirst ? 1 : 0), 1);
      const ring = Math.floor(ringIndex / 9);
      const onRing = Math.min(9, count);
      const angle = (ringIndex % onRing) / onRing * Math.PI * 2 - Math.PI / 2;
      return { node, x: CENTER_X + Math.cos(angle) * (150 + ring * 90), y: CENTER_Y + Math.sin(angle) * (125 + ring * 65) };
    });
  }, [layout, visibleNodes]);
  const byId = useMemo(() => new Map(positions.map((item) => [item.node.record_id, item])), [positions]);
  const inspectedNode = graph.nodes.find((node) => node.record_id === (hoveredId ?? selected));
  const inspectedEdge = graph.edges.find((edge) => edge.relationship_id === (hoveredId ?? selected));
  const graphTitleId = instanceId === "graph" ? "graph-title" : `graph-title-${instanceId}`;
  const graphArrowId = instanceId === "graph" ? "graph-arrow" : `graph-arrow-${instanceId}`;

  const selectNode = (id: string | null) => {
    setLocalSelection(id);
    onNodeSelect?.(id);
  };
  const selectEdge = (id: string | null) => {
    setLocalSelection(id);
    onEdgeSelect?.(id);
  };
  const collapseNode = (id: string) => {
    setCollapsed((current) => current.includes(id) ? current : [...current, id]);
    if (selected === id || selectedEdge?.source_record_id === id || selectedEdge?.target_record_id === id) {
      setLocalSelection(null);
      onNodeSelect?.(null);
      onEdgeSelect?.(null);
    }
  };
  const updateFamilies = (next: string[] | null) => {
    setFamilies(next);
    onRelationshipFamiliesChange?.(next);
  };
  const toggleFamily = (family: string) => {
    const current = activeFamilies === null ? familyOptions : activeFamilies;
    const next = activeFamilies === null ? [family] : current.includes(family) ? current.filter((value) => value !== family) : [...current, family];
    updateFamilies(activeFamilies !== null && next.length === familyOptions.length ? null : next);
  };
  const resetView = () => {
    setLocalSelection(null);
    setHoveredId(null);
    updateFamilies(null);
    setZoom(1);
    setPan({ x: 0, y: 0 });
    setLayout("RADIAL");
    setCollapsed([]);
    setFocusMode(false);
    onNodeSelect?.(null);
    onEdgeSelect?.(null);
  };
  const fitNodes = (targets: PositionedNode[]) => {
    if (!targets.length) return;
    const minX = Math.min(...targets.map((item) => item.x)) - 40;
    const maxX = Math.max(...targets.map((item) => item.x)) + 40;
    const minY = Math.min(...targets.map((item) => item.y)) - 40;
    const maxY = Math.max(...targets.map((item) => item.y)) + 40;
    const nextZoom = Math.min(1.46875, Math.max(.25, Math.min((VIEW_WIDTH - 30) / (maxX - minX), (VIEW_HEIGHT - 30) / (maxY - minY))));
    setZoom(nextZoom);
    setPan({ x: (CENTER_X - (minX + maxX) / 2) * nextZoom, y: (CENTER_Y - (minY + maxY) / 2) * nextZoom });
  };
  const selectionContext = (ids: string[]) => {
    const contextIds = new Set(ids);
    visibleEdges.forEach((edge) => {
      if (contextIds.has(edge.source_record_id) || contextIds.has(edge.target_record_id)) {
        contextIds.add(edge.source_record_id);
        contextIds.add(edge.target_record_id);
      }
    });
    return positions.filter((item) => contextIds.has(item.node.record_id));
  };
  const fitSelection = () => {
    if (selectedNode) fitNodes(selectionContext([selectedNode.record_id]));
    else if (selectedEdge) fitNodes(selectionContext([selectedEdge.source_record_id, selectedEdge.target_record_id]));
  };
  const panBy = (x: number, y: number) => setPan((current) => ({ x: current.x + x, y: current.y + y }));
  const beginPan = (event: ReactPointerEvent<SVGSVGElement>) => {
    if (event.target !== event.currentTarget) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    gesture.current = { pointerId: event.pointerId, startX: event.clientX, startY: event.clientY, panX: pan.x, panY: pan.y, moved: false };
  };
  const movePan = (event: ReactPointerEvent<SVGSVGElement>) => {
    const current = gesture.current;
    if (!current || current.pointerId !== event.pointerId) return;
    const rect = event.currentTarget.getBoundingClientRect();
    const dx = (event.clientX - current.startX) * VIEW_WIDTH / Math.max(rect.width, 1);
    const dy = (event.clientY - current.startY) * VIEW_HEIGHT / Math.max(rect.height, 1);
    current.moved ||= Math.abs(dx) > 1 || Math.abs(dy) > 1;
    setPan({ x: current.panX + dx, y: current.panY + dy });
  };
  const endPan = (event: ReactPointerEvent<SVGSVGElement>) => {
    const current = gesture.current;
    if (!current || current.pointerId !== event.pointerId) return;
    suppressBackgroundClick.current = current.moved;
    if (event.currentTarget.hasPointerCapture(event.pointerId)) event.currentTarget.releasePointerCapture(event.pointerId);
    gesture.current = null;
  };

  if (!graph.nodes.length) return <section className="graph-panel" aria-labelledby={graphTitleId}><h2 id={graphTitleId}>{heading}</h2><p>No evidence has been revealed.</p><p className="sr-only">Graph contains zero entities and zero relationships.</p></section>;
  return <section className="graph-panel graph-panel--ready" aria-labelledby={graphTitleId}>
    <div className="graph-toolbar"><div><span className="graph-eyebrow">FGA06 / PUBLISHED EVIDENCE</span><h2 id={graphTitleId}>{heading}</h2></div><span aria-live="polite">{visibleNodes.length} visible nodes · {visibleEdges.length} visible relationships</span>{graph.partial ? <span role="status" className="graph-partial-status">Partial view · {graph.omitted_node_count ?? 0} nodes and {graph.omitted_edge_count ?? 0} relationships omitted</span> : null}<button type="button" onClick={() => fitNodes(positions)}>Fit graph</button><button type="button" onClick={fitSelection} disabled={!selected}>Fit selection</button><button type="button" onClick={resetView}>Reset view</button></div>
    <div className="graph-controls" aria-label="Graph controls"><button type="button" onClick={() => setZoom((value) => Math.min(2, value + .12))} aria-label="Zoom in">+</button><button type="button" onClick={() => setZoom((value) => Math.max(.2, value - .12))} aria-label="Zoom out">−</button><button type="button" onClick={() => panBy(-35, 0)} aria-label="Pan left">←</button><button type="button" onClick={() => panBy(35, 0)} aria-label="Pan right">→</button><button type="button" onClick={() => panBy(0, -35)} aria-label="Pan up">↑</button><button type="button" onClick={() => panBy(0, 35)} aria-label="Pan down">↓</button><button type="button" onClick={() => setLayout("RADIAL")} aria-pressed={layout === "RADIAL"}>Circle layout</button><button type="button" onClick={() => setLayout("GRID")} aria-pressed={layout === "GRID"}>Grid layout</button><button type="button" onClick={() => setFocusMode((value) => !value)} aria-pressed={focusMode} disabled={!selected}>{focusMode ? "Show all nodes" : "Focus selection"}</button><div className="graph-family-filters" role="group" aria-label="Relationship families">{familyOptions.map((family) => <button key={family} type="button" aria-pressed={activeFamilies === null || activeFamilies.includes(family)} onClick={() => toggleFamily(family)}>{family.replaceAll("_", " ")}</button>)}</div></div>
    <svg className={`graph-canvas graph-canvas--${canvasDensity}`} data-testid="graph-canvas" role="application" aria-label={`${visibleNodes.length} nodes in current graph view`} viewBox={`0 0 ${VIEW_WIDTH} ${VIEW_HEIGHT}`} onPointerDown={beginPan} onPointerMove={movePan} onPointerUp={endPan} onPointerCancel={endPan} onWheel={(event) => { event.preventDefault(); setZoom((value) => Math.min(2, Math.max(.2, value + (event.deltaY < 0 ? .08 : -.08)))); }}>
      <defs><radialGradient id={`${graphArrowId}-glow`} cx="50%" cy="50%"><stop offset="0%" stopColor="#8f5a1f" stopOpacity=".42" /><stop offset="100%" stopColor="#24150a" stopOpacity="0" /></radialGradient><marker id={graphArrowId} markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 z" fill="#d5a44d" /></marker></defs>
      <rect className="graph-background" x="0" y="0" width={VIEW_WIDTH} height={VIEW_HEIGHT} fill="#050706" opacity=".98" />
      <g className="graph-rings" aria-hidden="true"><circle cx={CENTER_X} cy={CENTER_Y} r="95" /><circle cx={CENTER_X} cy={CENTER_Y} r="190" /><circle cx={CENTER_X} cy={CENTER_Y} r="285" /><circle cx={CENTER_X} cy={CENTER_Y} r="380" /><circle cx={CENTER_X} cy={CENTER_Y} r="70" fill={`url(#${graphArrowId}-glow)`} stroke="none" /></g>
      <g data-testid="graph-transform" transform={`translate(${pan.x} ${pan.y}) translate(${CENTER_X} ${CENTER_Y}) scale(${zoom}) translate(${-CENTER_X} ${-CENTER_Y})`}>
        {visibleEdges.map((edge) => {
          const source = byId.get(edge.source_record_id);
          const target = byId.get(edge.target_record_id);
          if (!source || !target) return null;
          const token = relationshipToken(edge);
          const active = selected === edge.relationship_id || hoveredId === edge.relationship_id;
          return <g key={edge.relationship_id} data-edge-id={edge.relationship_id} className={`graph-edge${active ? " graph-edge--active" : ""}`} role="button" tabIndex={0} aria-label={`${edge.relationship_type}, ${edge.relationship_id}`} onMouseEnter={() => setHoveredId(edge.relationship_id)} onMouseLeave={() => setHoveredId(null)} onClick={() => selectEdge(edge.relationship_id)} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); selectEdge(edge.relationship_id); } }}>
            <line className="graph-edge-hit" x1={source.x} y1={source.y} x2={target.x} y2={target.y} />
            <line x1={source.x} y1={source.y} x2={target.x} y2={target.y} stroke={token.stroke} strokeWidth={active ? 3.2 : 1.45} strokeDasharray={edge.relationship_family === "SHARED_ATTRIBUTE" ? "7 5" : undefined} opacity={active ? 1 : .64} markerEnd={edge.directed ? `url(#${graphArrowId})` : undefined} />
            {active ? <text className="graph-edge-label" x={(source.x + target.x) / 2} y={(source.y + target.y) / 2 - 7}>{edge.relationship_type.replaceAll("_", " ")}</text> : null}
          </g>;
        })}
        {positions.map(({ node, x, y }) => {
          const token = nodeToken(node);
          const active = selected === node.record_id;
          const hovered = hoveredId === node.record_id;
          const labelOpacity = canvasDensity === "very-dense" ? 0 : active || hovered ? 1 : .78;
          return <g key={node.record_id} className={`graph-node${active ? " graph-node--selected" : ""}${hovered ? " graph-node--hovered" : ""}`} data-node-id={node.record_id} role="button" tabIndex={0} aria-label={`${node.label}, ${node.record_id}`} onMouseEnter={() => setHoveredId(node.record_id)} onMouseLeave={() => setHoveredId(null)} onClick={(event) => { event.stopPropagation(); if (!suppressBackgroundClick.current) selectNode(node.record_id); suppressBackgroundClick.current = false; }} onKeyDown={(event) => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); selectNode(node.record_id); } }}>
            <circle className="graph-node-halo" cx={x} cy={y} r={active ? 34 : 29} stroke={active ? "#f6d58a" : token.fill} />
            <circle className="graph-node-ring" cx={x} cy={y} r="25" stroke={token.fill} />
            <circle className="graph-node-dot" cx={x} cy={y} r="19" fill={token.fill} />
            <text className="graph-node-glyph" x={x} y={y + 6}>{glyphFor(node.record_type)}</text>
            <text className="graph-node-label" opacity={labelOpacity} x={x} y={y + 43}>{shortLabel(node.label)}</text>
            <text className="graph-node-id" opacity={active ? 1 : .45} x={x} y={y + 56}>{node.record_id}</text>
          </g>;
        })}
      </g>
    </svg>
    <div className="graph-inspector" aria-live="polite">{inspectedNode ? <><strong>{inspectedNode.label}</strong><span>{inspectedNode.record_type} · {inspectedNode.record_id}</span><p>{inspectedNode.safe_summary || "Player-safe record; select it for its full dossier."}</p></> : inspectedEdge ? <><strong>{inspectedEdge.relationship_type}</strong><span>{inspectedEdge.relationship_family} · {inspectedEdge.relationship_id}</span><p>{inspectedEdge.player_safe_summary || "Player-safe relationship; select it for provenance and route."}</p></> : <><strong>Hover or select a node / edge</strong><span>FGA06 contextual inspection</span><p>The active selection opens its full dossier beside the graph.</p></>}</div>
    <div className="graph-legend" aria-label="Graph visual legend"><span><i className="legend-swatch legend-swatch--fraud" />Player-marked fraud</span><span><i className="legend-swatch legend-swatch--investigated" />Investigated</span><span><i className="legend-swatch legend-swatch--new" />Uninvestigated</span><span><i className="legend-line legend-line--direct" />Published relationship</span><span><i className="legend-line legend-line--working" />Working relationship</span></div>
    <section className="graph-semantic" aria-labelledby={`${graphTitleId}-semantic`}><h3 id={`${graphTitleId}-semantic`}>Semantic evidence list</h3><div>{visibleNodes.map((node) => <button key={node.record_id} type="button" onClick={() => selectNode(node.record_id)}>{glyphFor(node.record_type)} {node.label} ({node.record_id})</button>)}</div></section>
    <div className="graph-node-actions" aria-label="Graph node visibility actions">{visibleNodes.map((node) => <button key={node.record_id} type="button" aria-label={`Collapse ${node.label}`} onClick={() => collapseNode(node.record_id)}>Collapse {shortLabel(node.label)}</button>)}{collapsed.map((id) => { const node = graph.nodes.find((item) => item.record_id === id); return node ? <button key={id} type="button" aria-label={`Restore ${node.label}`} onClick={() => setCollapsed((current) => current.filter((item) => item !== id))}>Restore {shortLabel(node.label)}</button> : null; })}</div>
    <svg className="graph-minimap" viewBox="0 0 170 100" role="img" aria-label="Graph minimap"><rect x="1" y="1" width="168" height="98" rx="4" />{positions.map(({ node, x, y }) => <circle key={node.record_id} cx={x / VIEW_WIDTH * 166 + 2} cy={y / VIEW_HEIGHT * 94 + 3} r="2.5" className={selected === node.record_id ? "is-selected" : ""} />)}</svg>
  </section>;
}
