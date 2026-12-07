import { useRef, useState } from "react";
import { getWorkspace, submitCase } from "../api/client";
import type { Graph, Workspace } from "../api/contracts";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";

function newKey(): string {
  return globalThis.crypto?.randomUUID?.() ?? `submission-${Date.now()}-${Math.random().toString(36).slice(2)}`;
}

export function CaseSubmissionPanel({ workspace, graph }: { workspace: Workspace; graph: Graph }) {
  const { dispatchAction, transitionLocked } = useScreenRuntime();
  const [suspects, setSuspects] = useState<string[]>([]);
  const [selectedClaims, setSelectedClaims] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState("");
  const retryKey = useRef<string | null>(null);
  const submitted = workspace.round.status === "SUBMITTED";
  const claims = workspace.claim_options ?? [];
  const compactActorPicker = graph.nodes.length > 40;
  const actionCosts = workspace.action_costs ?? {};
  const identityCost = actionCosts.COMPARE_IDENTITIES;
  const graphCost = actionCosts.RUN_GRAPH_ANALYSIS;
  const paidActions = [
    identityCost !== undefined ? `identity comparison costs ${identityCost} credits` : "",
    graphCost !== undefined ? `graph analysis costs ${graphCost} credits` : "",
  ].filter(Boolean).join("; ");

  if (!workspace.submission_available) {
    return (
      <section className="case-submission-form" aria-labelledby="training-board-title">
        <h2 id="training-board-title">Training board complete</h2>
        <p>This spoiler-free Academy file has no evidence or submission contract. Reaching this board is the exercise; return to the catalogue when you are ready for a published case.</p>
      </section>
    );
  }

  const toggle = (value: string, values: string[], setValues: (next: string[]) => void) => {
    setValues(values.includes(value) ? values.filter((item) => item !== value) : [...values, value]);
    retryKey.current = null;
  };

  const submit = async () => {
    if (busy || submitted) return;
    setBusy(true);
    setFeedback("");
    const idempotencyKey = retryKey.current ?? newKey();
    retryKey.current = idempotencyKey;
    try {
      // Paid investigation actions can advance the server-side round version
      // while the board refresh is still rendering.  Read the authoritative
      // version immediately before the immutable submission so a valid case
      // is not rejected as stale merely because the panel held an older
      // workspace snapshot.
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
