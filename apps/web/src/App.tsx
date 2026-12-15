import { useScreenLocation } from "./screen-system/BrowserNavigationAdapter";
import { TransitionCoordinator } from "./screen-system/TransitionCoordinator";
import { screenConfigurationError, screenDefinitions } from "./screen-system/definitions";
import { ScreenHost } from "./screen-system/ScreenHost";
import { resolveComponent } from "./screen-system/componentRegistry";
import { ScreenRuntimeProvider } from "./screen-system/ScreenRuntimeContext";
import { actions } from "./screen-system/actions";
import { resolveTransition } from "./screen-system/machine";
import { locationFor } from "./screen-system/routeCodec";
import type { ActionId, TransitionPlan } from "./screen-system/contracts";
import { useNavigate } from "react-router-dom";
import { ConfigurationFailurePage } from "./pages/ConfigurationFailurePage";
import { useCallback, useEffect, useRef, useState } from "react";
import { ScreenLoadCoordinator } from "./screen-system/loadCoordinator";
import type { DataSourceId } from "./screen-system/contracts";
import { LaunchGate } from "./components/LaunchGate";
import { AUDIO_PREFERENCES_KEY } from "./narrative/audio";
import { LEGACY_SELECTION_ART } from "./narrative/legacyAssets";
import { AUDIO_SOURCES } from "./narrative/audioSources";

const DEFAULT_GAME_BACKGROUND = "/assets/board/v1/candidates/detective-office-variant-01.png";

function backgroundForScreen(screen: string, pathId: unknown): string {
  if (screen === "PATH_SELECTION") return LEGACY_SELECTION_ART.path;
  if (screen === "CASE_SELECTION") {
    const selection = LEGACY_SELECTION_ART.cases[pathId as keyof typeof LEGACY_SELECTION_ART.cases];
    return selection ?? LEGACY_SELECTION_ART.path;
  }
  return DEFAULT_GAME_BACKGROUND;
}

function isNavigationScreen(screen: string): boolean {
  return screen === "LAUNCH" || screen === "PATH_SELECTION" || screen === "CASE_SELECTION";
}

function isGameMusicScreen(screen: string): boolean {
  // The same user gesture that opens the game authorises the soundtrack for
  // the persistent investigation board.  Keep it alive across the route
  // transition instead of stopping the only music element at board entry.
  return isNavigationScreen(screen);
}

function navigationAudioAllowed(): boolean {
  if (typeof window === "undefined") return true;
  try {
    const saved = JSON.parse(window.localStorage.getItem(AUDIO_PREFERENCES_KEY) ?? "null") as { master?: number; music?: number; muted?: boolean; reducedSensory?: boolean } | null;
    return !saved?.muted && !saved?.reducedSensory && (saved?.master ?? 1) > 0 && (saved?.music ?? 0.7) > 0;
  } catch {
    return true;
  }
}

function playAudioSafely(audio: HTMLAudioElement): void {
  try {
    void Promise.resolve(audio.play()).catch(() => undefined);
  } catch {
    // Test environments and older browsers may not implement media playback.
  }
}

export function App() {
  if (screenConfigurationError) {
    return <div className="app-shell"><ConfigurationFailurePage code={screenConfigurationError.code} /></div>;
  }
  const { screen, context } = useScreenLocation();
  const navigate = useNavigate();
  const navigationMusic = useRef<HTMLAudioElement>(null);
  const [navigationMusicStarted, setNavigationMusicStarted] = useState(false);
  const [launchOpen, setLaunchOpen] = useState(screen !== "LAUNCH");
  const [transitionPlan, setTransitionPlan] = useState<TransitionPlan | null>(null);
  const [transitionLocked, setTransitionLocked] = useState(false);
  const loadCoordinator = useRef(new ScreenLoadCoordinator());
  const loadScreenModel = useCallback(async (source: DataSourceId, loadContext: typeof context) => {
    return loadCoordinator.current.load(source, loadContext);
  }, []);
  const abortScreenLoad = useCallback(() => loadCoordinator.current.abort(), []);
  useEffect(() => {
    const audio = navigationMusic.current;
    if (!audio || !navigationMusicStarted) return;
    if (!isGameMusicScreen(screen) || !navigationAudioAllowed()) {
      audio.pause();
      return;
    }
    playAudioSafely(audio);
  }, [navigationMusicStarted, screen]);
  useEffect(() => {
    if (screen !== "INVESTIGATION_BOARD" || navigationMusicStarted) return;
    const resumeGameMusic = () => {
      if (!navigationAudioAllowed()) return;
      setNavigationMusicStarted(true);
      const audio = navigationMusic.current;
      if (audio) {
        audio.volume = 0.62;
        playAudioSafely(audio);
      }
    };
    window.addEventListener("pointerdown", resumeGameMusic, { once: true });
    window.addEventListener("keydown", resumeGameMusic, { once: true });
    return () => {
      window.removeEventListener("pointerdown", resumeGameMusic);
      window.removeEventListener("keydown", resumeGameMusic);
    };
  }, [navigationMusicStarted, screen]);
  const handleTransitionComplete = useCallback((completedPlan: TransitionPlan) => {
    navigate(locationFor(screenDefinitions.get(completedPlan.target)!, completedPlan.context), { replace: completedPlan.history === "REPLACE" });
    setTransitionPlan(null);
    setTransitionLocked(false);
  }, [navigate]);
  const dispatchAction = useCallback(async (actionId: string, payload?: Record<string, string | number>): Promise<void> => {
    if (transitionLocked) return;
    const action = actions[actionId as ActionId];
    if (!action) throw new Error(`UNKNOWN_SCREEN_ACTION:${actionId}`);
    setTransitionLocked(true);
    try {
      const result = await action({ context, payload });
      const plan = resolveTransition(screenDefinitions.get(screen)!, context, result.event, screenDefinitions);
      if (!plan) throw new Error(`UNDECLARED_SCREEN_TRANSITION:${screen}:${result.event.type}`);
      setTransitionPlan(plan);
    } catch (error) {
      setTransitionLocked(false);
      throw error;
    }
  }, [context, navigate, screen, transitionLocked]);
  let Component: ReturnType<typeof resolveComponent>;
  try {
    Component = resolveComponent(screenDefinitions.get(screen)?.component ?? screen);
  } catch {
    return <div className="app-shell"><ConfigurationFailurePage code="SCREEN_COMPONENT_UNREGISTERED" /></div>;
  }
  const background = backgroundForScreen(screen, context.pathId);
  const enterGame = () => {
    setLaunchOpen(true);
    setNavigationMusicStarted(true);
    const audio = navigationMusic.current;
    if (audio && navigationAudioAllowed()) {
      audio.volume = 0.62;
      playAudioSafely(audio);
    }
    if (!document.fullscreenElement) void document.documentElement.requestFullscreen?.().catch(() => undefined);
    // The approved launch gate is the only landing screen.  Entering it goes
    // straight to path selection; the obsolete empty-board interstitial is
    // never rendered in the playable flow.
    navigate("/paths", { replace: true });
  };
  return (
    <div className={`app-shell app-shell--${screen.toLowerCase()}`}>
      <img className="game-background" data-optional-asset="true" src={background} alt="" aria-hidden="true" />
      <div className="game-background__scrim" aria-hidden="true" />
      <audio ref={navigationMusic} data-game-music data-navigation-music src={AUDIO_SOURCES["menu-selection"]} preload="auto" loop aria-label="Fraud Graph Arena menu music" />
      <div className="app-content" aria-hidden={screen === "LAUNCH" && !launchOpen ? true : undefined}>
        <TransitionCoordinator plan={transitionPlan} onComplete={handleTransitionComplete} />
        <header className="masthead">
          <span className="paw" aria-hidden="true">🐾</span>
          <span>The Dogtective Agency</span>
        </header>
        <ScreenRuntimeProvider value={{ context, dispatchAction, loadScreenModel, abortScreenLoad, transitionLocked }}>
          <ScreenHost definition={screenDefinitions.get(screen)!} screen={screen}>
            <Component />
          </ScreenHost>
        </ScreenRuntimeProvider>
      </div>
      {screen === "LAUNCH" && !launchOpen ? <LaunchGate onEnter={enterGame} /> : null}
    </div>
  );
}
