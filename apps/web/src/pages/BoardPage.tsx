import { useEffect, useMemo, useRef, useState } from "react";
import type { Graph, GraphEdge, Workspace } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { rememberRound } from "../state/session";
import { expandGraph } from "../api/graph";
import { GraphViewport } from "../board/GraphViewport";
import {
  GraphContextPanel,
  type GraphTarget,
} from "../board/GraphContextPanel";
import { CaseSubmissionPanel } from "../board/CaseSubmissionPanel";
import { selectBoardMode } from "../board/layout";
import { useScreenData } from "../screen-system/useScreenData";
import { useScreenLocation } from "../screen-system/BrowserNavigationAdapter";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { GenieTypewriter, type ConsoleKind } from "../board/GenieTypewriter";
import { BoardRadio } from "../board/BoardRadio";
import { useAudioManager } from "../narrative/AudioControls";
import { readBoardState, writeBoardState } from "../board/boardPersistence";

const BOARD_ARTWORK =
  "/assets/board/v1/fga-investigation-board-canonical-v1.png";
function formatBoardTime(seconds: number): string {
  const minutes = Math.floor(seconds / 60)
    .toString()
    .padStart(2, "0");
  const remainder = Math.max(0, seconds % 60)
    .toString()
    .padStart(2, "0");
  return `${minutes}:${remainder}`;
}

export function BoardPage() {
  const { context: routeContext } = useScreenLocation();
  const roundId = String(routeContext.roundId ?? "");
  const { dispatchAction, transitionLocked } = useScreenRuntime();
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
  const [localTimeRemaining, setLocalTimeRemaining] = useState(1200);
  const [localTimeStart, setLocalTimeStart] = useState(1200);
  const [localMoneyRemaining, setLocalMoneyRemaining] = useState<number | null>(
    null,
  );
  const [localMoneyStart, setLocalMoneyStart] = useState<number | null>(null);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [selectedEdgeId, setSelectedEdgeId] = useState<string | null>(null);
  const [graph, setGraph] = useState<Graph | null>(null);
  const [workingEdges, setWorkingEdges] = useState<GraphEdge[]>([]);
  const [investigatedIds, setInvestigatedIds] = useState<string[]>([]);
  const [graphError, setGraphError] = useState("");
  const [relationshipFamilies, setRelationshipFamilies] = useState<
    string[] | null
  >(null);
  const [fraudRecordIds, setFraudRecordIds] = useState<string[]>([]);
  const [claimIds, setClaimIds] = useState<string[]>([]);
  const [favoriteTargets, setFavoriteTargets] = useState<GraphTarget[]>([]);
  const [boardElement, setBoardElement] = useState<HTMLElement | null>(null);
  const [investigatorOpen, setInvestigatorOpen] = useState(false);
  const [boardFeedback, setBoardFeedback] = useState("");
  const restoredRoundRef = useRef<string | null>(null);
  const investigatorOpenButtonRef = useRef<HTMLButtonElement>(null);
  const investigatorCloseButtonRef = useRef<HTMLButtonElement>(null);
  const investigatorPanelRef = useRef<HTMLElement>(null);

  useEffect(() => {
    if (!boardElement) return;
    const updateMode = () =>
      setCompact(
        selectBoardMode(boardElement.clientWidth, boardElement.clientHeight) ===
          "COMPACT",
      );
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
    if (workspace) {
      setLocalTimeRemaining(workspace.round.time_remaining_seconds ?? 1200);
      setLocalTimeStart(workspace.time_start_seconds ?? 1200);
      setLocalMoneyRemaining(
        workspace.round.money_remaining ?? workspace.round.credits_remaining,
      );
      setLocalMoneyStart(
        workspace.coins_start ?? workspace.round.credits_remaining,
      );
    }
  }, [
    workspace?.round?.id,
    workspace?.round?.time_remaining_seconds,
    workspace?.round?.credits_remaining,
    workspace?.round?.money_remaining,
    workspace?.coins_start,
    workspace?.time_start_seconds,
  ]);
  useEffect(() => {
    if (workspace) rememberRound(workspace.round.id);
    else if (roundId) rememberRound(roundId);
  }, [workspace, roundId]);
  useEffect(() => {
    if (!workspace) return;
    const restored = readBoardState(workspace.round.id, workspace.graph, workspace.claim_options ?? []);
    restoredRoundRef.current = workspace.round.id;
    setSelectedNodeId(null);
    setSelectedEdgeId(null);
    setRelationshipFamilies(null);
    setFraudRecordIds(restored.fraudRecordIds);
    setClaimIds(restored.claimIds);
    setFavoriteTargets(restored.favoriteTargets);
    setWorkingEdges([]);
    setInvestigatedIds([]);
  }, [workspace?.round.id]);
  useEffect(() => {
    if (!workspace || restoredRoundRef.current !== workspace.round.id) return;
    writeBoardState(workspace.round.id, { fraudRecordIds, claimIds, favoriteTargets });
  }, [workspace?.round.id, fraudRecordIds, claimIds, favoriteTargets]);
  useEffect(() => {
    setGraph(workspace?.graph ?? null);
  }, [workspace?.graph]);
  useEffect(() => {
    if (!investigatorOpen) {
      return;
    }
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    investigatorCloseButtonRef.current?.focus();
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        event.preventDefault();
        setInvestigatorOpen(false);
        return;
      }
      if (event.key === "Tab") {
        const focusable =
          investigatorPanelRef.current?.querySelectorAll<HTMLElement>(
            'button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), a[href], [tabindex]:not([tabindex="-1"])',
          );
        if (!focusable?.length) return;
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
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

  return (
    <main
      ref={setBoardElement}
      data-board-mode={compact ? "COMPACT" : "FULL"}
      className={`board-shell${compact ? " board-shell--compact" : ""}`}
      aria-labelledby="board-title"
    >
      <div className="board-artboard">
        <img
          className="board-art"
          src={BOARD_ARTWORK}
          alt=""
          aria-hidden="true"
          onError={(event) => {
            event.currentTarget.onerror = null;
            event.currentTarget.src = "/assets/board/v1/fallback.svg";
          }}
        />
        <header className="board-hud" data-region="BOARD_STATUS">
          <div className="board-hud__path">
            <small>INVESTIGATION PATH</small>
            <span>{workspace.path_name}</span>
            <em>ACTIVE CASE FILE</em>
          </div>
          <div className="board-hud__case">
            <small>CASE FILE · {workspace.case.id}</small>
            <h1 id="board-title">{workspace.case.name}</h1>
            <span className="board-hud__case-id">
              FIELD DOSSIER · {workspace.round.status}
            </span>
          </div>
          <div className="board-hud__stats">
            <div className="board-hud__metric board-hud__metric--frauds">
              <small>FRAUDS FOUND</small>
              <strong>
                {leads} <span>/ {workspace.suspect_count || "—"}</span>
              </strong>
                <i aria-hidden="true">
                  {Array.from({ length: fraudSlots }, (_, index) => (
                    <b key={index} className={leads > index ? "is-filled" : ""} />
                  ))}
                </i>
            </div>
            <div className={`board-hud__metric board-hud__metric--time board-hud__metric--time-${timePressure}`} aria-live="polite">
              <small>TIME REMAINING</small>
              <strong>
                {workspace.round.status === "ACTIVE"
                  ? timeRemaining <= 0 ? "TIME EXPIRED" : formatBoardTime(timeRemaining)
                  : "—"}
              </strong>
              <i aria-hidden="true">
                <b
                  style={{
                    width: `${Math.max(0, Math.min(100, (timeRemaining / Math.max(1, localTimeStart)) * 100))}%`,
                  }}
                />
              </i>
            </div>
            <div className="board-hud__metric board-hud__metric--money">
              <small>FIELD FUNDS</small>
              <strong>{credits ?? "—"}</strong>
              <span className="board-hud__metric-note">CREDITS AVAILABLE</span>
            </div>
          </div>
          <BoardRadio
            manager={radioAudio}
            pressure={{
              coinsLeft: credits ?? 0,
              coinsStart: localMoneyStart ?? credits ?? 0,
              timeLeftSeconds: timeRemaining,
              timeStartSeconds: localTimeStart,
            }}
          />
        </header>
        <section
          className="board-graph-region"
          data-region="GRAPH_VIEWPORT"
          data-graph-density={
            currentGraph.nodes.length > 30 ? "dense" : "normal"
          }
          aria-label="Investigation graph region"
        >
          {graphError && (
            <p className="board-graph-error" role="alert">
              {graphError}
            </p>
          )}
          <div className="board-graph-surface">
            <GraphViewport
              graph={currentGraph}
              selectedNodeId={selectedNodeId}
              selectedEdgeId={selectedEdgeId}
              onNodeSelect={selectNode}
              onEdgeSelect={selectEdge}
              relationshipFamilies={relationshipFamilies}
              onRelationshipFamiliesChange={setRelationshipFamilies}
              fraudRecordIds={fraudRecordIds}
              investigatedRecordIds={investigatedIds}
              favoriteRecordIds={favoriteTargets.filter((target) => target.kind === "node").map((target) => target.id)}
              favoriteEdgeIds={favoriteTargets.filter((target) => target.kind === "edge").map((target) => target.id)}
              userAddedEdgeIds={userAddedEdgeIds}
              onAddRelationship={addWorkingRelationship}
            />
          </div>
          <aside
            className="board-graph-dossier"
            aria-label="Persistent graph dossier"
          >
            <GraphContextPanel
              graph={currentGraph}
              selectedNodeId={selectedNodeId}
              selectedEdgeId={selectedEdgeId}
              onNodeSelect={selectNode}
              onEdgeSelect={selectEdge}
              favoriteTargets={favoriteTargets}
              onToggleFavorite={toggleFavorite}
              fraudRecordIds={fraudRecordIds}
              onToggleFraud={toggleFraud}
              onExpandNode={(nodeId) => void expandSelectedNode(nodeId)}
              userAddedEdgeIds={userAddedEdgeIds}
              onDeleteRelationship={deleteWorkingRelationship}
            />
          </aside>
        </section>
        <section
          className="board-typewriter-region"
          data-region="TYPEWRITER_CONTROLS"
          aria-labelledby="genie-typewriter-title"
        >
          <h2 id="genie-typewriter-title" className="sr-only">Genie typewriter</h2>
          <GenieTypewriter
            key={workspace.round.id}
            workspace={workspace}
            onNodeSelect={selectNodeByCommand}
            onEdgeSelect={selectEdgeByCommand}
            onFraudSelect={markFraudByCommand}
            onClaimSelect={selectClaimByCommand}
            onClearSelection={() => {
              setSelectedNodeId(null);
              setSelectedEdgeId(null);
            }}
            onRelationshipsReveal={revealRelationships}
            onCommandCost={applyCommandCost}
            onBalanceUpdate={applyCommandBalance}
            creditsRemaining={credits}
            timeRemainingSeconds={timeRemaining}
            queryTarget="LAKEBASE"
          >
            <p className="typewriter-command-help">
              LOCAL BOARD COMMANDS · INSPECT NODE &lt;id&gt; · INSPECT EDGE
              &lt;id&gt; · MARK FRAUD &lt;id&gt; · USE CLAIM &lt;id&gt;
            </p>
          </GenieTypewriter>
        </section>
        <div className="board-feedback" role="status" aria-live="polite" aria-atomic="true">{boardFeedback}</div>
        <button
          ref={investigatorOpenButtonRef}
          className="board-investigator-trigger"
          type="button"
          aria-haspopup="dialog"
          aria-expanded={investigatorOpen}
          onClick={() => setInvestigatorOpen(true)}
        >
          File investigation
        </button>
        {investigatorOpen ? (
          <div className="board-investigator-modal" role="presentation">
            <button
              className="board-investigator-modal__backdrop"
              type="button"
              aria-label="Close file investigation"
              onClick={() => setInvestigatorOpen(false)}
            />
            <section
              ref={investigatorPanelRef}
              className="board-investigator-modal__panel"
              role="dialog"
              aria-modal="true"
              aria-labelledby="investigation-dialog-title"
            >
              <header className="board-investigator-modal__header">
                <div>
                  <span className="board-investigator-modal__eyebrow">
                    Case submission
                  </span>
                  <h2 id="investigation-dialog-title">
                    File the investigation
                  </h2>
                  <p>
                    Review your candidates and evidence before creating the
                    immutable receipt.
                  </p>
                </div>
                <button
                  ref={investigatorCloseButtonRef}
                  className="board-investigator-modal__close"
                  type="button"
                  aria-label="Close file investigation"
                  onClick={() => setInvestigatorOpen(false)}
                >
                  ×
                </button>
              </header>
              <div className="board-investigator-modal__content">
                <CaseSubmissionPanel
                  workspace={workspace}
                  graph={currentGraph}
                  creditsRemaining={credits}
                  selectedSuspectIds={fraudRecordIds}
                  selectedClaimIds={claimIds}
                  onSuspectToggle={toggleFraud}
                  onClaimToggle={toggleClaim}
                />
              </div>
            </section>
          </div>
        ) : null}
        <div className="board-hud__tools">
          <button
            className="board-back-button"
            type="button"
            disabled={transitionLocked}
            onClick={() => void dispatchAction("RETURN_TO_CATALOGUE")}
          >
            Back to {workspace.path_name}
          </button>
        </div>
      </div>
    </main>
  );
}
