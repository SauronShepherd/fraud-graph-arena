import { useEffect, useRef, useState } from "react";
import type { Graph, Workspace } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { rememberRound } from "../state/session";
import { GraphViewport } from "../board/GraphViewport";
import {
  GraphContextPanel,
  type GraphTarget,
} from "../board/GraphContextPanel";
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
  const {
    model: workspace,
    problem: loadProblem,
    retry,
  } = useScreenData<Workspace>(
    "ROUND_WORKSPACE",
    { roundId },
    `${roundId}:${attempt}`,
  );
  const radioAudio = useAudioManager();
  const [compact, setCompact] = useState(false);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedEdgeId, setSelectedEdgeId] = useState<string | null>(null);
  const [graph, setGraph] = useState<Graph | null>(null);
  const [workingEdges, setWorkingEdges] = useState<GraphEdge[]>([]);
  const [investigatedIds, setInvestigatedIds] = useState<string[]>([]);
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
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      document.body.style.overflow = previousOverflow;
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [investigatorOpen]);
  useEffect(() => {
    setInvestigatorOpen(false);
  }, [workspace?.round.id]);
  useEffect(() => {
    if (!investigatorOpen) investigatorOpenButtonRef.current?.focus();
  }, [investigatorOpen]);
  const baseGraph = graph ?? workspace?.graph ?? null;
  const mergedGraph = useMemo<Graph | null>(
    () =>
      baseGraph &&
      (workingEdges.length
        ? (() => {
            const edges = [...baseGraph.edges, ...workingEdges].filter(
              (edge, index, all) =>
                all.findIndex(
                  (candidate) =>
                    candidate.relationship_id === edge.relationship_id,
                ) === index,
            );
            return { ...baseGraph, edges, edge_count: edges.length };
          })()
        : baseGraph),
    [baseGraph, workingEdges],
  );
  const userAddedEdgeIds = useMemo(
    () => new Set(workingEdges.map((edge) => edge.relationship_id)),
    [workingEdges],
  );
  if (loadProblem)
    return (
      <ProblemPanel
        problem={loadProblem}
        onRetry={() => {
          setAttempt((n) => n + 1);
          retry();
        }}
      />
    );
  if (!workspace)
    return (
      <Loading message="Recovering the case file from authoritative state…" />
    );
  const currentGraph = mergedGraph ?? workspace.graph;
  const leads = fraudRecordIds.length;
  const fraudSlots = Math.max(3, workspace.suspect_count ?? 0);
  const timeRemaining = localTimeRemaining;
  const timePressure = timeRemaining <= localTimeStart * 0.1 ? "critical" : timeRemaining <= localTimeStart * 0.25 ? "warning" : "normal";
  const credits =
    localMoneyRemaining ??
    workspace.round.money_remaining ??
    workspace.round.credits_remaining;

  const selectNode = (id: string | null) => {
    if (id)
      setInvestigatedIds((ids) => (ids.includes(id) ? ids : [...ids, id]));
    setSelectedNodeId(id);
    setSelectedEdgeId(null);
    if (id) setBoardFeedback(`Selected node ${id}.`);
  };
  const selectEdge = (id: string | null) => {
    setSelectedEdgeId(id);
    setSelectedNodeId(null);
    if (id) setBoardFeedback(`Selected relationship ${id}.`);
  };
  const addWorkingRelationship = (sourceId: string, targetId: string) => {
    const existingWorking = currentGraph.edges.find((edge) => edge.relationship_id.startsWith("WORK-") && ((edge.source_record_id === sourceId && edge.target_record_id === targetId) || (edge.source_record_id === targetId && edge.target_record_id === sourceId)));
    if (existingWorking) {
      selectEdge(existingWorking.relationship_id);
      setBoardFeedback(`Working relationship ${existingWorking.relationship_id} is already on the board.`);
      return;
    }
    const [first, second] = [sourceId, targetId].sort();
    const id = `WORK-${first}-${second}`;
    setWorkingEdges((edges) => [
      ...edges,
      {
        relationship_id: id,
        source_record_id: sourceId,
        target_record_id: targetId,
        relationship_family: "INVESTIGATOR_ADDED",
        relationship_type: "WORKING_HYPOTHESIS",
        directed: true,
        provenance: "investigator-added",
        event_time: "",
        player_safe_summary:
          "Working hypothesis added by the investigator; it is not published evidence.",
      },
    ]);
    selectEdge(id);
    setBoardFeedback(`Working relationship ${id} added.`);
  };
  const deleteWorkingRelationship = (id: string) => {
    setWorkingEdges((edges) =>
      edges.filter((edge) => edge.relationship_id !== id),
    );
    if (selectedEdgeId === id) selectEdge(null);
  };
  const expandSelectedNode = async (nodeId: string) => {
    setGraphError("");
    try {
      const expanded = await expandGraph(roundId, currentGraph, nodeId);
      setGraph(expanded);
      setBoardFeedback(`Expanded the published neighbourhood for ${nodeId}.`);
    } catch (error) {
      setGraphError(
        error instanceof Error
          ? error.message
          : "The published neighbourhood could not be opened.",
      );
    }
  };
  const selectNodeByCommand = (id: string) => {
    if (!currentGraph.nodes.some((node) => node.record_id === id)) return false;
    selectNode(id);
    return true;
  };
  const selectEdgeByCommand = (id: string) => {
    if (!currentGraph.edges.some((edge) => edge.relationship_id === id))
      return false;
    selectEdge(id);
    return true;
  };
  const markFraudByCommand = (id: string) => {
    if (!currentGraph.nodes.some((node) => node.record_id === id)) return false;
    selectNode(id);
    setFraudRecordIds((current) =>
      current.includes(id) ? current : [...current, id],
    );
    setBoardFeedback(`Marked ${id} as a fraud candidate.`);
    return true;
  };
  const toggleFraud = (id: string) => {
    setFraudRecordIds((current) =>
      current.includes(id)
        ? current.filter((value) => value !== id)
        : [...current, id],
    );
    setBoardFeedback(`Updated fraud candidate ${id}.`);
  };
  const selectClaimByCommand = (id: string) => {
    if (!workspace.claim_options.some((claim) => claim.claim_id === id))
      return false;
    setClaimIds((current) =>
      current.includes(id)
        ? current.filter((value) => value !== id)
        : [...current, id],
    );
    setBoardFeedback(`Updated evidence claim ${id}.`);
    return true;
  };
  const toggleClaim = (id: string) =>
    setClaimIds((current) =>
      current.includes(id)
        ? current.filter((value) => value !== id)
        : [...current, id],
    );
  const toggleFavorite = (target: GraphTarget) =>
    setFavoriteTargets((current) =>
      current.some((item) => item.kind === target.kind && item.id === target.id)
        ? current.filter(
            (item) => item.kind !== target.kind || item.id !== target.id,
          )
        : [...current, target],
    );
  const revealRelationships = (rows: Record<string, unknown>[]) => {
    const revealed = rows.flatMap((row) => {
      const readText = (value: unknown, fallback: string, maxLength = 200) => {
        if (value === undefined || value === null) return fallback;
        if (typeof value !== "string" && typeof value !== "number") return "";
        const text = String(value).trim();
        return text.length > 0 && text.length <= maxLength ? text : "";
      };
      const relationshipId = readText(row.relationship_id ?? row.relationshipId, "");
      const source = readText(row.source_record_id ?? row.sourceRecordId, "");
      const target = readText(row.target_record_id ?? row.targetRecordId, "");
      if (!relationshipId || !source || !target || source === target) return [];
      return [
        {
          relationship_id: relationshipId,
          source_record_id: source,
          target_record_id: target,
          relationship_family: readText(row.relationship_family, "QUERY_RESULT"),
          relationship_type: readText(row.relationship_type, "DISCOVERED_RELATIONSHIP"),
          directed: String(row.directed ?? "true") !== "false",
          provenance: readText(row.provenance, "Genie query", 500),
          event_time: readText(row.event_time, "", 80),
          player_safe_summary: readText(row.player_safe_summary, "Relationship revealed by Genie.", 500),
        },
      ];
    });
    if (!revealed.length) return;
    setGraph((current) => {
      const base = current ?? workspace.graph;
      const existing = new Set(base.edges.map((edge) => edge.relationship_id));
      return {
        ...base,
        edges: [
          ...base.edges,
          ...revealed.filter((edge) => !existing.has(edge.relationship_id)),
        ],
        edge_count:
          base.edges.length +
          revealed.filter((edge) => !existing.has(edge.relationship_id)).length,
      };
    });
  };
  const applyCommandCost = (
    _kind: ConsoleKind,
    money: number,
    minutes: number,
  ) => {
    setLocalMoneyRemaining((value) =>
      Math.max(
        0,
        (value ?? workspace.round.money_remaining ?? workspace.round.credits_remaining) - money,
      ),
    );
    setLocalTimeRemaining((value) => Math.max(0, value - minutes * 60));
  };
  const applyCommandBalance = (nextCredits: number, nextTime: number) => {
    setLocalMoneyRemaining(nextCredits);
    setLocalTimeRemaining(nextTime);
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
