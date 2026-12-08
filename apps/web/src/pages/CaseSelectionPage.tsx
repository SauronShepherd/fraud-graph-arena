import { useState } from "react";
import type { CatalogueSection, ProblemDetails } from "../api/contracts";
import { Loading } from "../components/Loading";
import { ProblemPanel } from "../components/ProblemPanel";
import { ScreenLink } from "../screen-system/ScreenLink";
import { apiProblem, useScreenData } from "../screen-system/useScreenData";
import { useScreenLocation } from "../screen-system/BrowserNavigationAdapter";
import { useScreenRuntime } from "../screen-system/ScreenRuntimeContext";
import { LEGACY_SELECTION_ART } from "../narrative/legacyAssets";

export function CaseSelectionPage() {
  const { context: routeContext } = useScreenLocation();
  const pathId = String(routeContext.pathId ?? "");
  const { model: section, problem: loadProblem, retry } = useScreenData<CatalogueSection>("CATALOGUE_SECTION", { pathId }, pathId);
  const [problem, setProblem] = useState<ProblemDetails | null>(null);
  const [openingCase, setOpeningCase] = useState<string | null>(null);
  const { dispatchAction, transitionLocked } = useScreenRuntime();

  async function openCase(caseId: string) {
    setOpeningCase(caseId);
    setProblem(null);
    try {
      await dispatchAction("OPEN_CASE", { caseId });
    } catch (error: unknown) {
      const details = apiProblem(error);
      if (details) setProblem(details);
      setOpeningCase(null);
    }
  }

  if (problem || loadProblem) return <ProblemPanel problem={problem ?? loadProblem!} onRetry={loadProblem ? retry : undefined} />;
  if (!section) return <Loading message="Opening the catalogue…" />;
  const selectionArt = LEGACY_SELECTION_ART.cases[section.path.id as keyof typeof LEGACY_SELECTION_ART.cases];
  const casesOutsideAcademyArtwork = section.path.id === "DETECTIVE_ACADEMY"
    ? section.cases.filter((caseItem) => caseItem.id === "ACADEMY_001")
    : [];
  const casesInArtwork = section.cases.filter((caseItem) => !casesOutsideAcademyArtwork.includes(caseItem));

  const screenClass = section.path.id.toLowerCase().replaceAll("_", "-");

  return (
    <main className={`selection-screen selection-screen--cases selection-screen--${screenClass}`} aria-labelledby="case-selection-title">
      <div className="selection-stage">
        <div className="selection-artboard">
          {selectionArt ? <img className="selection-stage__art" src={selectionArt} alt={`Case dossiers for ${section.path.name}.`} /> : null}
          <div className="selection-stage__veil" aria-hidden="true" />
          <header className="selection-heading">
            <p className="eyebrow">Step 2 of 4 · {section.path.name}</p>
            <h1 id="case-selection-title">{section.path.ranked ? "Choose a case file" : "Choose a training file"}</h1>
            <p>Hover a dossier to read its brief. Click the lit area to open it.</p>
          </header>
          <ScreenLink className="selection-back-button" to="/paths" aria-label="Back to investigation paths"><span className="selection-back-button__paw" aria-hidden="true">🐾</span><span className="selection-back-button__copy"><small>CASE FILES</small><strong>Return to paths</strong></span></ScreenLink>
          {section.academy_curriculum && <section className="selection-brief" aria-labelledby="academy-curriculum-title">
            <p className="eyebrow">FGA-16 · machine-checked field manual</p>
            <h2 id="academy-curriculum-title">Academy qualification track</h2>
            <p>{section.academy_curriculum.scenario_count} mechanics · one complete loop</p>
          </section>}
          {section.cases.length === 0 ? (
            <section className="selection-empty">
              <h2>No published cases yet</h2>
              <p>{section.path.access_message}</p>
              <ScreenLink className="button secondary" to="/paths">Choose another path</ScreenLink>
            </section>
          ) : (
          <div className="selection-hotspots selection-hotspots--cases" aria-label={`${section.path.name} cases`}>
            {casesOutsideAcademyArtwork.map((caseItem) => (
              <button
                className="selection-training-card"
                key={caseItem.id}
                type="button"
                disabled={caseItem.status !== "OPEN" || openingCase !== null || transitionLocked}
                onClick={() => void openCase(caseItem.id)}
              >
                <span className="selection-training-card__eyebrow">Training file</span><strong>{caseItem.name}</strong><small>{openingCase === caseItem.id ? "Carrying the case file…" : caseItem.status === "OPEN" ? "Open training case" : `Case ${caseItem.status.toLowerCase()}`}</small>
              </button>
            ))}
            {casesInArtwork.map((caseItem, index) => (
              <article className={`selection-case selection-case--slot-${index + 1}`} key={caseItem.id}>
                <button
                  className={`selection-hotspot selection-hotspot--case-${index + 1}`}
                  type="button"
                  aria-label={`${caseItem.id}. ${caseItem.name}. ${caseItem.description}. ${openingCase === caseItem.id ? "Carrying the case file" : caseItem.status === "OPEN" ? section.path.ranked ? "Open case file" : "Open training case" : `Case ${caseItem.status.toLowerCase()}`}`}
                  disabled={caseItem.status !== "OPEN" || openingCase !== null || transitionLocked}
                  onClick={() => void openCase(caseItem.id)}
                ><span className="selection-hotspot__mobile-label">{caseItem.name}</span><small className="selection-hotspot__mobile-detail">{caseItem.status === "OPEN" ? "Open case file" : `Case ${caseItem.status.toLowerCase()}`}</small></button>
              </article>
            ))}
          </div>
        )}
          <p className="selection-hint" role="status">{section.cases.filter((item) => item.status === "OPEN").length} dossiers open · hover to reveal the investigator’s note</p>
        </div>
      </div>
    </main>
  );
}
