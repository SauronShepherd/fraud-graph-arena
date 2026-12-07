import { useEffect, useState } from "react";
import type { Graph, Workspace } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { rememberRound } from "../state/session";
import { GraphViewport } from "../board/GraphViewport";
import { GraphContextPanel, type GraphTarget } from "../board/GraphContextPanel";
import { CaseSubmissionPanel } from "../board/CaseSubmissionPanel";
import { selectBoardMode } from "../board/layout";
import { DebugOverlay } from "../board/DebugOverlay";
import { useScreenData } from "../screen-system/useScreenData";
import { useScreenLocation } from "../screen-system/BrowserNavigationAdapter";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { GenieTypewriter } from "../board/GenieTypewriter";
import { BoardRadio } from "../board/BoardRadio";
import { useAudioManager } from "../narrative/AudioControls";

const BOARD_ARTWORK = "/assets/board/v1/fga-investigation-board-canonical-v1.png";
function formatBoardTime(seconds: number): string {
  const minutes = Math.floor(seconds / 60).toString().padStart(2, "0");
  const remainder = Math.max(0, seconds % 60).toString().padStart(2, "0");
  return `${minutes}:${remainder}`;
}

export function BoardPage() {
  const { context: routeContext } = useScreenLocation();
  const roundId = String(routeContext.roundId ?? "");
  const { dispatchAction, transitionLocked } = useScreenRuntime();
  const [attempt, setAttempt] = useState(0);
  const { model: workspace, problem: loadProblem, retry } = useScreenData<Workspace>("ROUND_WORKSPACE", { roundId }, `${roundId}:${attempt}`);
  const radioAudio = useAudioManager();
  const [compact, setCompact] = useState(false);
  const [localTimeRemaining, setLocalTimeRemaining] = useState(1200);
  const [localTimeStart, setLocalTimeStart] = useState(1200);
  const [localMoneyRemaining, setLocalMoneyRemaining] = useState<number | null>(null);
  const [localMoneyStart, setLocalMoneyStart] = useState<number | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedEdgeId, setSelectedEdgeId] = useState<string | null>(null);
  const [graph, setGraph] = useState<Graph | null>(null);
  const [graphError] = useState("");
  const [relationshipFamilies, setRelationshipFamilies] = useState<string[] | null>(null);
  const [fraudRecordIds, setFraudRecordIds] = useState<string[]>([]);
  const [claimIds, setClaimIds] = useState<string[]>([]);
  const [favoriteTargets, setFavoriteTargets] = useState<GraphTarget[]>([]);
  const [boardElement, setBoardElement] = useState<HTMLElement | null>(null);

  useEffect(() => {
    if (!boardElement) return;
    const updateMode = () => setCompact(selectBoardMode(boardElement.clientWidth, boardElement.clientHeight) === "COMPACT");
    updateMode();
    if (typeof ResizeObserver !== "undefined") {
      const observer = new ResizeObserver(updateMode);
      observer.observe(boardElement);
      return () => observer.disconnect();
    }
    window.addEventListener("resize", updateMode);
    return () => window.removeEventListener("resize", updateMode);
  }, [boardElement]);

  useEffect(() => { if (workspace) { setLocalTimeRemaining(workspace.round.time_remaining_seconds ?? 1200); setLocalTimeStart(workspace.time_start_seconds ?? 1200); setLocalMoneyRemaining(workspace.round.money_remaining ?? workspace.round.credits_remaining); setLocalMoneyStart(workspace.coins_start ?? workspace.round.credits_remaining); } }, [workspace?.round?.id, workspace?.round?.time_remaining_seconds, workspace?.round?.credits_remaining, workspace?.coins_start, workspace?.time_start_seconds]);
  useEffect(() => { if (workspace) rememberRound(workspace.round.id); else if (roundId) rememberRound(roundId); }, [workspace, roundId]);
  useEffect(() => {
    setSelectedNodeId(null);
    setSelectedEdgeId(null);
    setRelationshipFamilies(null);
    setFraudRecordIds([]);
    setClaimIds([]);
    setFavoriteTargets([]);
  }, [workspace?.round.id]);
  useEffect(() => { setGraph(workspace?.graph ?? null); }, [workspace?.graph]);
  if (loadProblem) return <ProblemPanel problem={loadProblem} onRetry={() => { setAttempt((n) => n + 1); retry(); }} />;
  if (!workspace) return <Loading message="Recovering the case file from authoritative state…" />;
  const currentGraph = graph ?? workspace.graph;
  const score = workspace.round.score ?? 0;
  const leads = fraudRecordIds.length;
  const timeRemaining = localTimeRemaining;
  const credits = localMoneyRemaining ?? workspace.round.money_remaining ?? workspace.round.credits_remaining;

  const selectNode = (id: string | null) => {
    setSelectedNodeId(id);
    setSelectedEdgeId(null);
  };
  const selectEdge = (id: string | null) => {
    setSelectedEdgeId(id);
    setSelectedNodeId(null);
  };
  const selectNodeByCommand = (id: string) => {
    if (!currentGraph.nodes.some((node) => node.record_id === id)) return false;
    selectNode(id);
    return true;
  };
  const selectEdgeByCommand = (id: string) => {
    if (!currentGraph.edges.some((edge) => edge.relationship_id === id)) return false;
    selectEdge(id);
    return true;
  };
  const markFraudByCommand = (id: string) => {
    if (!currentGraph.nodes.some((node) => node.record_id === id)) return false;
    selectNode(id);
    setFraudRecordIds((current) => current.includes(id) ? current : [...current, id]);
    return true;
  };
  const toggleFraud = (id: string) => {
    setFraudRecordIds((current) => current.includes(id) ? current.filter((value) => value !== id) : [...current, id]);
  };
  const selectClaimByCommand = (id: string) => {
    if (!workspace.claim_options.some((claim) => claim.claim_id === id)) return false;
    setClaimIds((current) => current.includes(id) ? current.filter((value) => value !== id) : [...current, id]);
    return true;
  };
  const toggleClaim = (id: string) => setClaimIds((current) => current.includes(id) ? current.filter((value) => value !== id) : [...current, id]);
  const toggleFavorite = (target: GraphTarget) => setFavoriteTargets((current) => current.some((item) => item.kind === target.kind && item.id === target.id) ? current.filter((item) => item.kind !== target.kind || item.id !== target.id) : [...current, target]);
  const revealRelationships = (rows: Record<string, unknown>[]) => {
    const revealed = rows.flatMap((row) => {
      const relationshipId = String(row.relationship_id ?? row.relationshipId ?? "");
      const source = String(row.source_record_id ?? row.sourceRecordId ?? "");
      const target = String(row.target_record_id ?? row.targetRecordId ?? "");
      if (!relationshipId || !source || !target) return [];
      return [{ relationship_id: relationshipId, source_record_id: source, target_record_id: target, relationship_family: String(row.relationship_family ?? "QUERY_RESULT"), relationship_type: String(row.relationship_type ?? "DISCOVERED_RELATIONSHIP"), directed: String(row.directed ?? "true") !== "false", provenance: String(row.provenance ?? "Genie query"), event_time: String(row.event_time ?? ""), player_safe_summary: String(row.player_safe_summary ?? "Relationship revealed by Genie.") }];
    });
    if (!revealed.length) return;
    setGraph((current) => {
      const base = current ?? workspace.graph;
      const existing = new Set(base.edges.map((edge) => edge.relationship_id));
      return { ...base, edges: [...base.edges, ...revealed.filter((edge) => !existing.has(edge.relationship_id))], edge_count: base.edges.length + revealed.filter((edge) => !existing.has(edge.relationship_id)).length };
    });
  };
  const applyCommandCost = (_kind: "normal" | "graphframes" | "zingg", money: number, minutes: number) => {
    setLocalMoneyRemaining((value) => Math.max(0, (value ?? workspace.round.credits_remaining) - money));
    setLocalTimeRemaining((value) => Math.max(0, value - minutes * 60));
  };

  return <main ref={setBoardElement} data-board-mode={compact ? "COMPACT" : "FULL"} className={`board-shell${compact ? " board-shell--compact" : ""}`} aria-labelledby="board-title">
    <div className="board-artboard">
      <img className="board-art" src={BOARD_ARTWORK} alt="" aria-hidden="true" />
      <header className="board-hud" data-region="BOARD_STATUS">
        <div className="board-hud__path"><small>PATH</small><span>{workspace.path_name}</span></div>
        <div className="board-hud__case"><small>CASE</small><h1 id="board-title">{workspace.case.name}</h1><span className="board-hud__case-id">{workspace.case.id}</span></div>
        <div className="board-hud__stats"><div className="board-hud__metric"><small>SCORE</small><strong>{score.toLocaleString()}</strong></div><div className="board-hud__metric"><small>FRAUDS</small><strong>{leads} / {workspace.suspect_count || "—"}</strong></div><div className="board-hud__metric"><small>TIME LEFT</small><strong>{workspace.round.status === "ACTIVE" ? formatBoardTime(timeRemaining) : "—"}</strong></div><div className="board-hud__metric"><small>MONEY</small><strong>{credits ?? "—"}</strong></div></div>
      </header>
      <section className="board-graph-region" data-region="GRAPH_VIEWPORT" data-graph-density={currentGraph.nodes.length > 30 ? "dense" : "normal"} aria-label="Investigation graph region">
        <div className="board-graph-region__heading"><h2>Investigation graph</h2><p>Drag to pan · scroll to zoom · click a node or edge to inspect it</p></div>
        {graphError && <p className="board-graph-error" role="alert">{graphError}</p>}
        <div className="board-graph-surface"><GraphViewport graph={currentGraph} selectedNodeId={selectedNodeId} selectedEdgeId={selectedEdgeId} onNodeSelect={selectNode} onEdgeSelect={selectEdge} relationshipFamilies={relationshipFamilies} onRelationshipFamiliesChange={setRelationshipFamilies} /></div>
        <aside className="board-graph-dossier" aria-label="Persistent graph dossier">
          <GraphContextPanel graph={currentGraph} selectedNodeId={selectedNodeId} selectedEdgeId={selectedEdgeId} onNodeSelect={selectNode} onEdgeSelect={selectEdge} favoriteTargets={favoriteTargets} onToggleFavorite={toggleFavorite} fraudRecordIds={fraudRecordIds} onToggleFraud={toggleFraud} />
          <CaseSubmissionPanel workspace={workspace} graph={currentGraph} selectedSuspectIds={fraudRecordIds} selectedClaimIds={claimIds} onSuspectToggle={toggleFraud} onClaimToggle={toggleClaim} />
        </aside>
      </section>
      <BoardRadio manager={radioAudio} pressure={{ coinsLeft: credits ?? 0, coinsStart: localMoneyStart ?? credits ?? 0, timeLeftSeconds: timeRemaining, timeStartSeconds: localTimeStart }} />
      <section className="board-typewriter-region" data-region="TYPEWRITER_CONTROLS" aria-label="Genie typewriter">
        <GenieTypewriter workspace={workspace} onNodeSelect={selectNodeByCommand} onEdgeSelect={selectEdgeByCommand} onFraudSelect={markFraudByCommand} onClaimSelect={selectClaimByCommand} onClearSelection={() => { setSelectedNodeId(null); setSelectedEdgeId(null); }} onRelationshipsReveal={revealRelationships} onCommandCost={applyCommandCost}>
          <p className="typewriter-command-help">LOCAL BOARD COMMANDS · INSPECT NODE &lt;id&gt; · INSPECT EDGE &lt;id&gt; · MARK FRAUD &lt;id&gt; · USE CLAIM &lt;id&gt;</p>
        </GenieTypewriter>
      </section>
      <div className="board-hud__tools"><button className="board-back-button" type="button" disabled={transitionLocked} onClick={() => void dispatchAction("RETURN_TO_CATALOGUE")}>Back to {workspace.path_name}</button></div>
    </div>
    <DebugOverlay mode={compact ? "COMPACT" : "FULL"} />
  </main>;
}
