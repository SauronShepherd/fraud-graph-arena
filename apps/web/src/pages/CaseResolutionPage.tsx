import { useEffect, useState } from "react";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import type { ComicPage, ComicSequence, ResolutionContext } from "../api/contracts";
import { useScreenData } from "../screen-system/useScreenData";
import { useScreenLocation } from "../screen-system/BrowserNavigationAdapter";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { AudioControls, useAudioManager, useAudioPreferences } from "../narrative/AudioControls";
import type { AudioManager } from "../narrative/audio";
import { recordTranscriptOpen } from "../narrative/transcript";
import { OptionalAudioCue } from "../narrative/OptionalAudioCue";
import { PanelByPanelComic } from "../narrative/PanelByPanelComic";

interface ClosingNarrativeProps {
  pages: ComicPage[];
  sequence: ComicSequence;
  variant: string;
  audioManager: AudioManager;
}

function ClosingNarrative({ pages, sequence, variant, audioManager }: ClosingNarrativeProps) {
  const [skipped, setSkipped] = useState(false);
  return <section className="resolution-dialogue" aria-labelledby="closing-title">
    <h2 id="closing-title">The closing note · {variant.toLowerCase()}</h2>
    {skipped ? <p className="comic-skip-note" role="status">The closing comic was skipped. The case receipt remains available below.</p> : <PanelByPanelComic pages={pages} sequence={sequence} immersive onSkip={() => setSkipped(true)} onImageError={(pageId) => { audioManager.record("MISSING_ASSET", pageId); audioManager.record("FALLBACK_ACTIVATED", pageId); }} audioManager={audioManager} />}
  </section>;
}

export function CaseResolutionPage() {
  const { context } = useScreenLocation();
  const { dispatchAction, transitionLocked } = useScreenRuntime();
  const audioManager = useAudioManager();
  const audioPreferences = useAudioPreferences(audioManager);
  const roundId = String(context.roundId ?? "");
  const { model, problem, retry } = useScreenData<ResolutionContext>("RESOLUTION_CONTEXT", { roundId }, roundId);
  if (problem) return <ProblemPanel problem={problem} onRetry={retry} />;
  if (!model) return <Loading message="Reading the final case receipt…" />;
  const sequence = model.closing?.sequence;
  const closureVariant = model.submission.ending_code === "CLEAN_COLLAR" ? "EXCELLENT" : model.submission.ending_code === "THE_SCENT_WENT_COLD" || model.submission.ending_code === "CASE_CLOSED_KENNEL_WRECKED" ? "PARTIAL" : "FAILED";
  const closing = sequence ? sequence.variants?.[closureVariant] ?? sequence.pages : [];
  const catalogueName = model.closing?.case.path_id === "DETECTIVE_ACADEMY" ? "Academy catalogue" : "case catalogue";
  return <main className="resolution-shell" data-resolution-screen="public" data-reduced-sensory={audioPreferences.reducedSensory ? "true" : "false"} data-reduced-motion={sequence?.reduced_motion_behavior ?? "static"} aria-labelledby="resolution-title">
    <header className="resolution-header"><p className="eyebrow">Case receipt · immutable submission</p><h1 id="resolution-title">{model.submission.ending_title}</h1><p className="resolution-score">{model.submission.score} / 1000 · {model.submission.ending_code}</p></header>
    <section className="resolution-verdict"><p>{model.submission.ending_narrative}</p><dl><div><dt>Evidence quality</dt><dd>{model.submission.dimensions.evidence_quality}</dd></div><div><dt>Relationship reading</dt><dd>{model.submission.dimensions.relationship_interpretation}</dd></div><div><dt>Protected actors</dt><dd>{model.submission.dimensions.protected_actor_discipline}</dd></div><div><dt>Efficiency</dt><dd>{model.submission.dimensions.efficiency}</dd></div><div><dt>Credits left</dt><dd>{model.submission.credits_remaining}</dd></div></dl></section>
    {sequence && closing.length > 0 && <ClosingNarrative pages={closing} sequence={sequence} variant={closureVariant} audioManager={audioManager} />}
    <footer className="resolution-footer">
      {sequence?.fictionalization_statement && <details className="resolution-utility"><summary>Case note · fictionalization and evidence boundary</summary><p className="comic-fictionalization">{sequence.fictionalization_statement}</p></details>}
      <details className="resolution-utility"><summary>Radio and optional audio</summary><div className="resolution-utility__content">{sequence ? <OptionalAudioCue assetIds={sequence.audio_asset_ids} manager={audioManager} /> : null}<AudioControls manager={audioManager} /></div></details>
      <details className="resolution-utility"><summary>Investigation ledger</summary><section className="resolution-ledger" aria-labelledby="ledger-title"><h2 id="ledger-title">Investigation ledger</h2><ol>{model.ledger.entries.map((entry) => <li key={entry.entry_id}>{entry.action.replaceAll("_", " ")} · {entry.entry_type.toLowerCase()} {entry.amount} · {entry.status.toLowerCase()} · {entry.balance_after} left</li>)}</ol></section></details>
      <button className="button secondary" type="button" disabled={transitionLocked} onClick={() => void dispatchAction("RETURN_TO_CATALOGUE")}>Back to {catalogueName}</button>
    </footer>
  </main>;
}
