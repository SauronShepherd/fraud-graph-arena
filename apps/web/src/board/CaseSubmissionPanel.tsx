import { useRef, useState } from "react";
import { ApiProblem, getWorkspace, submitCase } from "../api/client";
import type { Graph, Workspace } from "../api/contracts";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";

function newKey(): string {
  return globalThis.crypto?.randomUUID?.() ?? `submission-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

interface CaseSubmissionPanelProps {
  workspace: Workspace;
  graph: Graph;
  creditsRemaining?: number | null;
  selectedSuspectIds?: readonly string[];
  selectedClaimIds?: readonly string[];
  onSuspectToggle?(id: string): void;
  onClaimToggle?(id: string): void;
}

export function CaseSubmissionPanel({ workspace, graph, creditsRemaining, selectedSuspectIds, selectedClaimIds, onSuspectToggle, onClaimToggle }: CaseSubmissionPanelProps) {
  const { dispatchAction, transitionLocked } = useScreenRuntime();
  const [localSuspects, setLocalSuspects] = useState<string[]>([]);
  const [localClaims, setLocalClaims] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState("");
  const [confirming, setConfirming] = useState(false);
  const retryKey = useRef<string | null>(null);
  const submitted = workspace.round.status === "SUBMITTED";
  const claims = workspace.claim_options ?? [];
  const compactActorPicker = graph.nodes.length > 40;
  const actionCosts = workspace.action_costs ?? {};
  const paidActions = [
    actionCosts.COMPARE_IDENTITIES !== undefined ? `identity comparison costs ${actionCosts.COMPARE_IDENTITIES} credits` : "",
    actionCosts.RUN_GRAPH_ANALYSIS !== undefined ? `graph analysis costs ${actionCosts.RUN_GRAPH_ANALYSIS} credits` : "",
  ].filter(Boolean).join("; ");

  if (!workspace.submission_available) {
    return <section className="case-submission-form" aria-labelledby="training-board-title"><h2 id="training-board-title">Training board complete</h2><p>This Academy file has no evidence or submission contract. Return to the catalogue when you are ready for a published case.</p></section>;
  }

  const submit = async () => {
    if (busy || submitted) return;
    if (suspects.length === 0) {
      setFeedback("Add at least one fraud candidate before filing the investigation.");
      return;
    }
    if (missingRequiredClaims.length) {
      setFeedback(`Select the required claim${missingRequiredClaims.length === 1 ? "" : "s"} before filing.`);
      return;
    }
    if (!confirming) {
      setConfirming(true);
      setFeedback("");
      return;
    }
    setBusy(true);
    setFeedback("");
    const idempotencyKey = retryKey.current ?? newKey();
    retryKey.current = idempotencyKey;
    try {
      const currentWorkspace = await getWorkspace(workspace.round.id);
      await submitCase(workspace.round.id, { idempotency_key: idempotencyKey, suspect_record_ids: suspects, evidence_claim_ids: selectedClaims, expected_round_version: currentWorkspace.round.version });
      retryKey.current = null;
      await dispatchAction("OPEN_RESOLUTION");
    } catch (caught) {
      const problem = caught instanceof ApiProblem ? caught.problem : null;
      const code = problem?.code?.toUpperCase() ?? "";
      const message = problem?.status === 409 || code.includes("CONFLICT") || code.includes("VERSION")
        ? "The case changed on the server. Review the current evidence and try again."
        : problem?.status === 503 || code.includes("BACKEND") || code.includes("NETWORK")
          ? "The case service could not be reached. Check the connection and retry."
          : "The server rejected this receipt. Review the candidates and claims, then retry.";
      setFeedback(`${message} The same key protects the ledger.`);
    } finally {
      setBusy(false);
    }
  };

  return (
    <fieldset className="case-submission-form" aria-labelledby="submission-title">
      <legend id="submission-title">Submit the case</legend>
      <p className="economy-receipt"><strong>{workspace.round.credits_remaining} credits left.</strong> Navigation and hypotheses are free{paidActions ? `; ${paidActions}.` : "."}</p>
      <p>Choose the records you are prepared to name. Similarity is a lead; the receipt is a conclusion.</p>
      <div className="submission-checklist">
        <h3>Suspects and actors</h3>
        {compactActorPicker ? (
          <label className="submission-picker" htmlFor="submission-suspects">
            <span>Choose one or more visible records</span>
            <select id="submission-suspects" multiple size={5} value={suspects} disabled={busy || submitted} onChange={(event) => { setSuspects(Array.from(event.currentTarget.selectedOptions, (option) => option.value)); retryKey.current = null; }}>
              {graph.nodes.map((node) => <option key={node.record_id} value={node.record_id}>{node.label} · {node.record_id}</option>)}
            </select>
            <small>Use Ctrl/Cmd-click to name more than one actor. The list is the published graph, not a verdict.</small>
          </label>
        ) : graph.nodes.map((node) => <label key={node.record_id}><input type="checkbox" checked={suspects.includes(node.record_id)} disabled={busy || submitted} onChange={() => toggle(node.record_id, suspects, setSuspects)} /> {node.label} <small>{node.record_id}</small></label>)}
      </div>
      <div className="submission-checklist">
        <h3>Evidence claims</h3>
        {claims.length > 0 ? claims.map((claim) => <label key={claim.claim_id}><input type="checkbox" checked={selectedClaims.includes(claim.claim_id)} disabled={busy || submitted} onChange={() => toggle(claim.claim_id, selectedClaims, setSelectedClaims)} /> {claim.label} <small>{claim.required ? "Required" : "Optional"}</small></label>) : <p>No player-facing evidence declarations are available for this package.</p>}
      </div>
      <p className="submission-warning">The submission is immutable. The board will score the evidence quality, relationship reading, protected-actor discipline and credit use.</p>
      <button type="button" disabled={busy || submitted || transitionLocked} onClick={() => void submit()}>{busy ? "Filing receipt…" : submitted ? "Case submitted" : "Submit investigation"}</button>
      {feedback && <p role="alert">{feedback}</p>}
    </fieldset>
  );
}
