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
  const suspects = selectedSuspectIds ? [...selectedSuspectIds] : localSuspects;
  const selectedClaims = selectedClaimIds ? [...selectedClaimIds] : localClaims;
  const requiredClaims = claims.filter((claim) => claim.required);
  const missingRequiredClaims = requiredClaims.filter((claim) => !selectedClaims.includes(claim.claim_id));
  const hasSubmissionBlocker = suspects.length === 0 || missingRequiredClaims.length > 0;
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

  return <section className="case-submission-form" aria-labelledby="submission-title">
    <h2 id="submission-title">File the investigation</h2>
    <p className="economy-receipt"><strong>{creditsRemaining ?? workspace.round.money_remaining ?? workspace.round.credits_remaining} credits left.</strong>{paidActions ? ` ${paidActions}.` : " Navigation is free."}</p>
    <p className="submission-instruction">Mark suspects from the graph dossier or typewriter, then attach the claims that support the receipt.</p>
    <div className="submission-readout"><h3>Board selections</h3><p><strong>{suspects.length}</strong> fraud candidate{suspects.length === 1 ? "" : "s"} marked from the graph or typewriter.</p><p><strong>{selectedClaims.length}/{claims.length}</strong> evidence declarations attached from the typewriter.</p>{suspects.length ? <p className="submission-readout__ids">Candidates: {suspects.join(", ")}</p> : null}</div>
    <fieldset className="submission-reference"><legend>Evidence declarations for Genie</legend>{claims.length ? <div className="submission-claim-list">{claims.map((claim) => <label key={claim.claim_id} className={`submission-claim${claim.required ? " submission-claim--required" : ""}`}><input type="checkbox" checked={selectedClaims.includes(claim.claim_id)} onChange={() => { if (onClaimToggle) onClaimToggle(claim.claim_id); else setLocalClaims((current) => current.includes(claim.claim_id) ? current.filter((id) => id !== claim.claim_id) : [...current, claim.claim_id]); }} /><span><code>{claim.claim_id}</code> — {claim.label}{claim.required ? <strong> · required</strong> : null}</span></label>)}</div> : <p>No player-facing evidence declarations are available for this package.</p>}<p className="submission-reference__hint">Type <code>MARK FRAUD &lt;record-id&gt;</code> or <code>USE CLAIM &lt;claim-id&gt;</code> in the machine to update this receipt.</p></fieldset>
    <p className="submission-warning">The submission is immutable. A lead is not a verdict; the receipt records the graph reading and the bounded evidence.</p>
    {confirming && !hasSubmissionBlocker ? <p className="submission-confirmation" role="alert">You are filing {suspects.length} suspect{suspects.length === 1 ? "" : "s"} with {selectedClaims.length}/{claims.length} claims. This receipt is irreversible.</p> : null}
    {hasSubmissionBlocker ? <p className="submission-blocker" role="alert">{suspects.length === 0 ? "Add at least one fraud candidate to continue." : `Select ${missingRequiredClaims.length} required claim${missingRequiredClaims.length === 1 ? "" : "s"} to continue.`}</p> : null}
    <button type="button" disabled={busy || submitted || transitionLocked || hasSubmissionBlocker} onClick={() => void submit()}>{busy ? "Filing receipt…" : submitted ? "Case submitted" : confirming ? "Confirm and file investigation" : "Review and file investigation"}</button>
    {feedback && <p role="alert">{feedback}</p>}
  </section>;
}
