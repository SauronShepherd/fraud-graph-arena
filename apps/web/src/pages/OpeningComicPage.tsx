import { useEffect, useMemo, useState } from "react";
import type { Opening, ProblemDetails } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { rememberRound } from "../state/session";
import { apiProblem, useScreenData } from "../screen-system/useScreenData";
import { useScreenLocation } from "../screen-system/BrowserNavigationAdapter";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { AudioControls, useAudioManager, useAudioPreferences } from "../narrative/AudioControls";
import { recordTranscriptOpen } from "../narrative/transcript";
import { OptionalAudioCue } from "../narrative/OptionalAudioCue";

export function OpeningComicPage() {
  const { context: routeContext } = useScreenLocation();
  const roundId = String(routeContext.roundId ?? "");
  const { model: opening, problem: loadProblem, retry } = useScreenData<Opening>("ROUND_OPENING", { roundId }, roundId);
  const [problem, setProblem] = useState<ProblemDetails | null>(null);
  const [finishing, setFinishing] = useState(false);
  const [imageFailed, setImageFailed] = useState(false);
  const { dispatchAction, transitionLocked } = useScreenRuntime();
  const audioManager = useAudioManager();
  const audioPreferences = useAudioPreferences(audioManager);
  const pageNumber = Number(routeContext.page ?? 1);

  useEffect(() => { if (opening) rememberRound(opening.round.id); }, [opening]);

  const currentIndex = useMemo(() => {
    if (!opening) return 0;
    if (!Number.isInteger(pageNumber)) return 0;
    return Math.min(Math.max(pageNumber - 1, 0), opening.sequence.pages.length - 1);
  }, [opening, pageNumber]);

  useEffect(() => {
    setImageFailed(false);
  }, [currentIndex]);

  useEffect(() => {
    if (!opening?.sequence.preload_next) return;
    const next = opening.sequence.pages[currentIndex + 1];
    if (!next) return;
    const image = new Image();
    image.src = next.image_url;
  }, [currentIndex, opening]);

  async function finish(completion: "FINISHED" | "SKIPPED" = "FINISHED") {
    setFinishing(true);
    setProblem(null);
    try {
      await dispatchAction(completion === "SKIPPED" ? "SKIP_INTRO" : "COMPLETE_INTRO");
    } catch (error: unknown) {
      const details = apiProblem(error);
      if (details) setProblem(details);
      setFinishing(false);
    }
  }

  if (problem || loadProblem) return <ProblemPanel problem={problem ?? loadProblem!} onRetry={loadProblem ? retry : undefined} />;
  if (!opening) return <Loading message="Projecting the case briefing…" />;

  const page = opening.sequence.pages[currentIndex];
  const isFirst = currentIndex === 0;
  const isLast = currentIndex === opening.sequence.pages.length - 1;

  return (
    <main className="panel comic-shell" data-reduced-sensory={audioPreferences.reducedSensory ? "true" : "false"} data-reduced-motion={opening.sequence.reduced_motion_behavior}>
      <p className="eyebrow">Step 3 of 4 · Opening comic</p>
      <h1>{opening.case.name}</h1>
      <p className="comic-progress" aria-live="polite">
        Page {currentIndex + 1} of {opening.sequence.pages.length}
      </p>
      <article className="comic-page" aria-labelledby="comic-page-title">
        <div className="comic-frame">
          {imageFailed ? (
            <div className="comic-fallback" role="img" aria-label={page.alt_text}>
              <span aria-hidden="true">🐾</span>
              <p>Illustration unavailable. The transcript remains available to read.</p>
            </div>
          ) : (
            <img src={page.image_url} alt={page.alt_text} onError={() => { setImageFailed(true); audioManager.record("MISSING_ASSET", page.id); audioManager.record("FALLBACK_ACTIVATED", page.id); }} />
          )}
        </div>
        <div className="comic-caption">
          <p className="eyebrow">{page.id}</p>
          <h2 id="comic-page-title">{page.title}</h2>
          <p className="comic-caption-text">{page.caption || page.narration}</p>
          <details onToggle={(event) => recordTranscriptOpen(event.currentTarget, audioManager)}>
            <summary>Open transcript</summary>
            <p className="comic-transcript">{page.transcript || page.narration}</p>
          </details>
        </div>
      </article>
      <div className="actions comic-actions">
        <button
          className="button secondary"
          type="button"
          disabled={isFirst || finishing || transitionLocked}
          onClick={() => void dispatchAction("CHANGE_INTRO_PAGE", { page: currentIndex })}
        >
          Previous page
        </button>
        {!isLast ? (
          <button
            className="button"
            type="button"
            disabled={finishing || transitionLocked}
            onClick={() => void dispatchAction("CHANGE_INTRO_PAGE", { page: currentIndex + 2 })}
          >
            Next page
          </button>
        ) : (
          <button className="button" type="button" disabled={finishing || transitionLocked} onClick={() => void finish()}>{finishing ? "Opening the board…" : opening.case.path_id === "DETECTIVE_ACADEMY" ? "Enter the Academy" : "Enter the case board"}</button>
        )}
        {opening.sequence.skippable && !isLast ? (
            <button className="text-button" type="button" disabled={finishing || transitionLocked} onClick={() => void finish("SKIPPED")}>
            Skip introduction
          </button>
        ) : null}
      </div>
      <p className="comic-fictionalization">{opening.sequence.fictionalization_statement}</p>
      <OptionalAudioCue assetIds={opening.sequence.audio_asset_ids} manager={audioManager} />
      <AudioControls manager={audioManager} />
    </main>
  );
}
