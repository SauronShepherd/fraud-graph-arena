import { useMemo } from "react";
import type { CatalogueSections } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { useScreenData } from "../screen-system/useScreenData";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { LEGACY_SELECTION_ART } from "../narrative/legacyAssets";

export function PathSelectionPage() {
  const { model, problem, retry } = useScreenData<CatalogueSections>("CATALOGUE_SECTIONS", {}, "paths");
  const paths = useMemo(() => model?.sections ?? [], [model]);
  const { dispatchAction, transitionLocked } = useScreenRuntime();

  if (problem) return <ProblemPanel problem={problem} onRetry={retry} />;
  if (paths.length === 0) return <Loading message="Inspecting available paths…" />;

  return (
    <main className="selection-screen selection-screen--paths" aria-labelledby="path-selection-title">
      <div className="selection-stage">
        <div className="selection-artboard">
          <img className="selection-stage__art" src={LEGACY_SELECTION_ART.path} alt="Four investigation paths: Detective Academy, Puppy, Adult Dog and Senior Dog." />
          <div className="selection-stage__veil" aria-hidden="true" />
          <header className="selection-heading">
            <p className="eyebrow">Step 1 of 4 · Investigation paths</p>
            <h1 id="path-selection-title">Choose your investigation path</h1>
            <p>Hover a dossier to inspect it. Click the lit area to enter.</p>
          </header>
          <div className="selection-hotspots selection-hotspots--paths" aria-label="Investigation paths">
            {paths.map((path) => {
              const isOpen = path.status === "OPEN";
              const hotspotClass = `selection-hotspot selection-hotspot--${path.id.toLowerCase().replaceAll("_", "-")}`;
              const label = `${path.name}. ${path.ranked ? "Ranked path" : "Training path"}. ${path.description}. ${path.access_message}`;
              return isOpen ? <button className={hotspotClass} data-status={path.status} key={path.id} type="button" disabled={transitionLocked} aria-label={label} onClick={() => void dispatchAction("SELECT_PATH", { pathId: path.id })}><span className="selection-hotspot__mobile-label">{path.name}</span><small className="selection-hotspot__mobile-detail">{path.ranked ? "Ranked path" : "Training path"}</small></button> : <button className={hotspotClass} data-status={path.status} key={path.id} type="button" disabled aria-label={label}><span className="selection-hotspot__mobile-label">{path.name}</span><small className="selection-hotspot__mobile-detail">Unavailable</small></button>;
            })}
          </div>
        </div>
        <p className="selection-hint" role="status">{paths.filter((path) => path.status === "OPEN").length} dossiers open · hover to reveal the investigator’s note</p>
      </div>
    </main>
  );
}
