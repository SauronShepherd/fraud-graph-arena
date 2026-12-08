import { useRef, useState } from "react";
import { getWorkspace, submitCase } from "../api/client";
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
  const retryKey = useRef<string | null>(null);
  const submitted = workspace.round.status === "SUBMITTED";
  const claims = workspace.claim_options ?? [];
  const suspects = selectedSuspectIds ? [...selectedSuspectIds] : localSuspects;
  const selectedClaims = selectedClaimIds ? [...selectedClaimIds] : localClaims;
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
    setBusy(true);
    setFeedback("");
    const idempotencyKey = retryKey.current ?? newKey();
    retryKey.current = idempotencyKey;
    try {
      const currentWorkspace = await getWorkspace(workspace.round.id);
      await submitCase(workspace.round.id, { idempotency_key: idempotencyKey, suspect_record_ids: suspects, evidence_claim_ids: selectedClaims, expected_round_version: currentWorkspace.round.version });
      retryKey.current = null;
      await dispatchAction("OPEN_RESOLUTION");
    } catch {
      setFeedback("The receipt could not be filed. Retry without changing the selected evidence; the same key protects the ledger.");
    } finally {
      setBusy(false);
    }
  };

  return <section className="case-submission-form" aria-labelledby="submission-title">
    <h2 id="submission-title">File the investigation</h2>
    <p className="economy-receipt"><strong>{creditsRemaining ?? workspace.round.money_remaining ?? workspace.round.credits_remaining} credits left.</strong>{paidActions ? ` ${paidActions}.` : " Navigation is free."}</p>
    <p className="submission-instruction">Mark suspects from the graph dossier or typewriter, then attach the claims that support the receipt.</p>
    <div className="submission-readout"><h3>Board selections</h3><p><strong>{suspects.length}</strong> fraud candidate{suspects.length === 1 ? "" : "s"} marked from the graph or typewriter.</p><p><strong>{selectedClaims.length}/{claims.length}</strong> evidence declarations attached from the typewriter.</p>{suspects.length ? <p className="submission-readout__ids">Candidates: {suspects.join(", ")}</p> : null}</div>
    <div className="submission-reference"><h3>Evidence declarations for Genie</h3>{claims.length ? <ul>{claims.map((claim) => <li key={claim.claim_id}><code>{claim.claim_id}</code> — {claim.label}{claim.required ? " · required" : ""}</li>)}</ul> : <p>No player-facing evidence declarations are available for this package.</p>}<p className="submission-reference__hint">Type <code>MARK FRAUD &lt;record-id&gt;</code> or <code>USE CLAIM &lt;claim-id&gt;</code> in the machine to update this receipt.</p></div>
    <p className="submission-warning">The submission is immutable. A lead is not a verdict; the receipt records the graph reading and the bounded evidence.</p>
    <button type="button" disabled={busy || submitted || transitionLocked} onClick={() => void submit()}>{busy ? "Filing receipt…" : submitted ? "Case submitted" : "Submit investigation"}</button>
    {feedback && <p role="alert">{feedback}</p>}
  </section>;
}
