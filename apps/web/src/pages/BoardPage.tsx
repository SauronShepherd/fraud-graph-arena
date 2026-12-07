import { useEffect, useRef, useState } from "react";
import type { Graph, Workspace } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { rememberRound } from "../state/session";
import { GraphViewport } from "../board/GraphViewport";
import { InvestigationActions } from "../board/InvestigationActions";
import { CaseSubmissionPanel } from "../board/CaseSubmissionPanel";
import { selectBoardMode } from "../board/layout";
import { DebugOverlay } from "../board/DebugOverlay";
import { AudioControls, useAudioManager } from "../narrative/AudioControls";
import { useScreenData } from "../screen-system/useScreenData";
import { useScreenLocation } from "../screen-system/BrowserNavigationAdapter";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { expandGraph } from "../api/graph";
import { ArticleGraphLab } from "../board/ArticleGraphLab";
import { GenieTypewriter } from "../board/GenieTypewriter";

const BOARD_ARTWORK = "/assets/board/v1/fga-investigation-board-canonical-v1.png";
const BOARD_TIME_LIMIT_SECONDS = 20 * 60;

function formatBoardTime(seconds: number): string {
  const minutes = Math.floor(seconds / 60).toString().padStart(2, "0");
  const remainder = Math.max(0, seconds % 60).toString().padStart(2, "0");
  return `${minutes}:${remainder}`;
}

export function BoardPage() {
  const { context: routeContext } = useScreenLocation();
  const roundId = String(routeContext.roundId ?? "");
  const { dispatchAction, transitionLocked } = useScreenRuntime();
  const audioManager = useAudioManager();
  const [attempt, setAttempt] = useState(0);
  const { model: workspace, problem: loadProblem, retry } = useScreenData<Workspace>("ROUND_WORKSPACE", { roundId }, `${roundId}:${attempt}`);
  const [compact, setCompact] = useState(false);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedEdgeId, setSelectedEdgeId] = useState<string | null>(null);
  const [graph, setGraph] = useState<Graph | null>(null);
  const [expandingNodeId, setExpandingNodeId] = useState<string | null>(null);
  const [graphError, setGraphError] = useState("");
  const [relationshipFamilies, setRelationshipFamilies] = useState<string[] | null>(null);
  const [articleGraphOpen, setArticleGraphOpen] = useState(false);
  const [boardElement, setBoardElement] = useState<HTMLElement | null>(null);
  const expansionSequence = useRef(0);
  const expansionAbort = useRef<AbortController | null>(null);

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

  useEffect(() => {
    if (!workspace || workspace.round.status !== "ACTIVE") {
      setElapsedSeconds(0);
      return;
    }
    const startedAt = workspace.round.started_at ? Date.parse(workspace.round.started_at) : Date.now();
    const update = () => setElapsedSeconds(Math.max(0, Math.floor((Date.now() - startedAt) / 1000)));
    update();
    const timer = window.setInterval(update, 1000);
    return () => window.clearInterval(timer);
  }, [workspace?.round.id, workspace?.round.started_at, workspace?.round.status]);
  useEffect(() => { if (workspace) rememberRound(workspace.round.id); else if (roundId) rememberRound(roundId); }, [workspace, roundId]);
  useEffect(() => { setSelectedNodeId(null); setSelectedEdgeId(null); setRelationshipFamilies(null); }, [workspace?.round.id]);
  useEffect(() => { setGraph(workspace?.graph ?? null); }, [workspace?.graph]);
  useEffect(() => () => {
    expansionAbort.current?.abort();
    expansionAbort.current = null;
  }, [roundId]);

  if (loadProblem) return <ProblemPanel problem={loadProblem} onRetry={() => { setAttempt((n) => n + 1); retry(); }} />;
  if (!workspace) return <Loading message="Recovering the case file from authoritative state…" />;
  const currentGraph = graph ?? workspace.graph;
  const score = workspace.round.score ?? 0;
  const leads = workspace.round.frauds_found ?? workspace.suspect_count;
  const timeRemaining = workspace.round.time_remaining_seconds ?? Math.max(0, BOARD_TIME_LIMIT_SECONDS - elapsedSeconds);
  const credits = workspace.round.money_remaining ?? workspace.round.credits_remaining;
  const handleExpand = (nodeId: string) => {
    if (!currentGraph) return;
    setGraphError("");
    setExpandingNodeId(nodeId);
    const sequence = ++expansionSequence.current;
    expansionAbort.current?.abort();
    const controller = new AbortController();
    expansionAbort.current = controller;
    void expandGraph(roundId, currentGraph, nodeId, controller.signal)
      .then((expanded) => {
        if (sequence === expansionSequence.current) setGraph(expanded);
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted || sequence !== expansionSequence.current) return;
        setGraphError("The evidence room could not expand this view. Nothing has been changed.");
      })
      .finally(() => {
        if (sequence === expansionSequence.current) {
          expansionAbort.current = null;
          setExpandingNodeId(null);
        }
      });
  };

  return <main ref={setBoardElement} data-board-mode={compact ? "COMPACT" : "FULL"} className={`board-shell${compact ? " board-shell--compact" : ""}`} aria-labelledby="board-title">
    <div className="board-artboard">
      <img className="board-art" src={BOARD_ARTWORK} alt="" aria-hidden="true" />
      <header className="board-hud" data-region="BOARD_STATUS">
        <div className="board-hud__path"><small>PATH</small><span>{workspace.path_name}</span></div>
        <div className="board-hud__case"><small>CASE</small><h1 id="board-title">{workspace.case.name}</h1><span className="board-hud__case-id">{workspace.case.id}</span></div>
        <div className="board-hud__stats">
          <div className="board-hud__metric"><small>SCORE</small><strong>{score.toLocaleString()}</strong></div>
          <div className="board-hud__metric"><small>LEADS</small><strong>{leads}</strong></div>
          <div className="board-hud__metric"><small>TIME LEFT</small><strong>{workspace.round.status === "ACTIVE" ? formatBoardTime(timeRemaining) : "—"}</strong></div>
          <div className="board-hud__metric"><small>CREDITS</small><strong>{credits ?? "—"}</strong></div>
        </div>
        <button className="board-hud__lab" type="button" onClick={() => setArticleGraphOpen(true)} aria-label="Open the FGA graph lab">⌘</button>
      </header>
      <section className="board-graph-region" data-region="GRAPH_VIEWPORT" data-graph-density={currentGraph && currentGraph.nodes.length > 30 ? "dense" : "normal"} aria-label="Investigation graph region">
        <div className="board-graph-region__heading"><h2>Investigation graph</h2><p>Drag to pan · scroll to zoom · click a node to select</p></div>
        {graphError && <p className="board-graph-error" role="alert">{graphError}</p>}
        {currentGraph && <GraphViewport graph={currentGraph} selectedNodeId={selectedNodeId} selectedEdgeId={selectedEdgeId} onNodeSelect={setSelectedNodeId} onEdgeSelect={setSelectedEdgeId} expandingNodeId={expandingNodeId} onExpand={handleExpand} relationshipFamilies={relationshipFamilies} onRelationshipFamiliesChange={setRelationshipFamilies} />}
      </section>
      <section className="board-typewriter-region" data-region="TYPEWRITER_CONTROLS" aria-label="Genie typewriter">
        <GenieTypewriter workspace={workspace}>
          <details className="board-investigator-drawer">
            <summary>Open graph tools · Zingg · evidence ledger</summary>
            <div className="board-investigator-drawer__body">
              <h2 className="sr-only" id="board-tools-title">Investigation tools</h2>
              <InvestigationActions workspace={workspace} graph={currentGraph} selectedNodeId={selectedNodeId} boardMode onMutation={() => setAttempt((value) => value + 1)} />
              <details className="board-tool-section board-submission-section" name="board-toolset">
                <summary>File the investigation · review suspects and claims</summary>
                <CaseSubmissionPanel workspace={workspace} graph={currentGraph} />
              </details>
            </div>
          </details>
        </GenieTypewriter>
      </section>
      <div className="board-hud__tools"><AudioControls manager={audioManager} /><button className="board-back-button" type="button" disabled={transitionLocked} onClick={() => void dispatchAction("RETURN_TO_CATALOGUE")}>Back to {workspace.path_name}</button></div>
      <ArticleGraphLab open={articleGraphOpen} onClose={() => setArticleGraphOpen(false)} />
    </div>
    <DebugOverlay mode={compact ? "COMPACT" : "FULL"} />
  </main>;
}
