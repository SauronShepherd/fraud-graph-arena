import { useEffect, useMemo, useState } from "react";
import type { Opening, ProblemDetails } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { rememberRound } from "../state/session";
import { apiProblem, useScreenData } from "../screen-system/useScreenData";
import { useScreenLocation } from "../screen-system/BrowserNavigationAdapter";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { useAudioManager, useAudioPreferences } from "../narrative/AudioControls";
import { PanelByPanelComic } from "../narrative/PanelByPanelComic";

export function OpeningComicPage() {
  const { context: routeContext } = useScreenLocation();
  const roundId = String(routeContext.roundId ?? "");
  const { model: opening, problem: loadProblem, retry } = useScreenData<Opening>("ROUND_OPENING", { roundId }, roundId);
  const [problem, setProblem] = useState<ProblemDetails | null>(null);
  const [finishing, setFinishing] = useState(false);
  const { dispatchAction, transitionLocked } = useScreenRuntime();
  const audioManager = useAudioManager();
  const audioPreferences = useAudioPreferences(audioManager);
  const pageNumber = Number(routeContext.page ?? 1);

  useEffect(() => { if (opening) rememberRound(opening.round.id); }, [opening]);

  const currentIndex = useMemo(() => {
    if (!opening) return 0;
    if (!Number.isInteger(pageNumber)) return 0;
    return Math.min(Math.max(pageNumber - 1, 0), (opening.sequence?.pages?.length ?? 1) - 1);
  }, [opening, pageNumber]);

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

  return (
    <main className="comic-experience" data-reduced-sensory={audioPreferences.reducedSensory ? "true" : "false"} data-reduced-motion={opening.sequence.reduced_motion_behavior}>
      <h1 className="sr-only">{opening.case.name}</h1>
      <PanelByPanelComic
        pages={opening.sequence.pages}
        sequence={opening.sequence}
        currentIndex={currentIndex}
        immersive
        onIndexChange={(index) => { if (!transitionLocked && !finishing) void dispatchAction("CHANGE_INTRO_PAGE", { page: index + 1 }); }}
        onComplete={() => { if (!transitionLocked && !finishing) void finish(); }}
        onSkip={opening.sequence.skippable ? () => { if (!transitionLocked && !finishing) void finish("SKIPPED"); } : undefined}
        onImageError={(pageId) => { audioManager.record("MISSING_ASSET", pageId); audioManager.record("FALLBACK_ACTIVATED", pageId); }}
        audioManager={audioManager}
      />
      <p className="sr-only" role="status" aria-live="polite">{finishing ? "Opening the case board…" : ""}</p>
    </main>
  );
}
