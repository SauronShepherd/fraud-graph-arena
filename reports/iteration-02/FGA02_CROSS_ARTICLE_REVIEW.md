# FGA-02 cross-article review and implementation log

## Scope

- Branch: `FGA-02`
- Implementation commit: `f1110a439f6220c106e3e9f51a22436cb8c1957c`
- Tag: `fga02-v1`
- Article reviewed: `C:\ANGEL\Personal\Articles\FGA\🕵️ FGA 02 Typewriter of the Living Dead 🐶.docx`
- Reference material: the FGA master outline, the FGA-01 handoff, the FGA-02 source branch, and the existing Iteration 02 gate.
- Databricks profile: `fga`; boundary probe only.

The article was kept inside the historical FGA-02 boundary: a playable, responsive detective-office board with separate artwork, controls, dynamic content, logical regions, coordinate mapping, responsive recomposition, accessibility, localisation, honest empty states, and reusable empty templates. No later graph or canonical-data capability was backfilled into this branch.

## Baseline and first failures

The original gate was run before the corrections and exposed three actionable problems plus one intentional release boundary:

1. Python passed: 47 tests.
2. Release lineage passed and the board manifest was valid.
3. The approved-artwork check failed with `approved artwork is required for release closure`. This is an external requirement. No approval metadata was fabricated.
4. The first frontend Vitest run failed all 14 tests in five files because Node 26's jsdom environment did not expose `window.localStorage`; the shared setup called `.clear()` on `undefined`.
5. The first Playwright run passed three tests and failed the three viewport assertions because exact text `ACTIVE` matched both the round-status badge and the `ACTIVE` value in the case paper.
6. An initial attempt to rerun npm checks from the repository root failed because `package.json` lives under `apps/web`. The checks were immediately rerun from the correct package directory and were not treated as product failures.

The baseline gate also reported `clean_before_gate: false` because the workspace already contained user files and review artefacts, including `consolidate_fga_outline.py`, `qualification/`, and previous report folders. None of those files were staged or overwritten.

## Corrections made

### Test harness

`apps/web/src/test/setup.ts` now supplies a small in-memory `Storage` implementation when Node 26 does not provide `window.localStorage`. The existing cleanup contract remains unchanged and each test still starts with an empty store.

### Accessible end-to-end assertion

`apps/web/e2e/investigation-board.spec.ts` now asserts the accessible label `Round status ACTIVE` instead of searching for an ambiguous exact text node. This tests the intended UI contract and remains stable when the case paper contains the same status value.

### Article cleanup and receipt

The external DOCX was edited without changing the repository's historical code boundary:

- removed four duplicated closing handoff paragraphs;
- removed 154 empty numbered paragraphs that Word rendered as blank bullets and artificial vertical gaps;
- appended a `Release Receipt` with the actual test results, the approved-artwork limitation, and the Databricks read-only boundary.

The document was rendered after the cleanup. The first 37-page render exposed the blank-bullet defect. After the cleanup the document rendered to 31 pages; all 31 pages were inspected at 100% and the receipt page was verified separately.

The prescribed `render_docx.py` workflow could not start because LibreOffice/`soffice` is not installed on this Windows host. The documented fallback was used: Microsoft Word COM exported the DOCX to PDF and the bundled `pdf2image` renderer produced page PNGs for visual inspection. This limitation is recorded rather than silently treating the fallback as the primary renderer.

## Final verification

The final gate was run after commit `f1110a4` and recorded in `reports/iteration-02/gate.json`:

| Check | Result |
|---|---|
| Python suite | 47 passed |
| Release lineage | pass |
| Board manifest | valid |
| Approved artwork | pending external approval; gate remains non-qualified |
| Frontend typecheck | pass |
| Frontend build | pass; 39 modules |
| Vitest | 14 passed across 5 files |
| Playwright | 6 passed |
| DOCX visual QA | 31/31 pages inspected after cleanup |

The overall gate correctly remains `fully_qualified: false` solely because approved artwork is still an external prerequisite. The executable tests and build checks are green, and the article does not claim more than that.

## Databricks boundary evidence

After the final implementation commit, profile `fga` ran:

```sql
SELECT 1 AS fga02_boundary_probe
```

against `sda_dev.sandbox` on warehouse `eded42c9d0a69b84`. The statement succeeded with one row containing `1`; statement ID `01f1e31b-ffc4-183b-b548-328f42e0635c`. The full receipt is in [databricks-profile-fga-boundary-cross-review.json](databricks-profile-fga-boundary-cross-review.json).

This was deliberately read-only. No Databricks tables, volumes, graph data, or publication state were changed. FGA-02 therefore claims a Databricks profile boundary probe, not canonical persistence or investigation qualification.

## Lessons learned

- A shared browser test harness must provide the platform primitives that the runtime assumes, especially when Node upgrades change jsdom behaviour.
- Assertions should name the semantic contract, not a repeated presentation string.
- A visual article can contain a real formatting defect even when its prose is correct; blank numbered paragraphs are not harmless whitespace when they change page rhythm and create false list items.
- A historical branch should record an external release blocker honestly instead of manufacturing approval evidence.
- The article's empty graph and paper are intentionally useful boundaries, not missing evidence. They demonstrate layout, accessibility, responsiveness, and honest absence without pretending that FGA-02 has later graph functionality.
- The correct npm working directory is part of the reproducible test procedure.
- A Databricks profile probe is useful for connectivity, but it is not a substitute for a qualified persistence or publication run.

## Audit trail

- Baseline gate: `reports/iteration-02/gate.json` before the final corrections.
- Final gate: `reports/iteration-02/gate.json` at source commit `f1110a4`.
- Databricks receipt: `reports/iteration-02/databricks-profile-fga-boundary-cross-review.json`.
- Rendered QA: `reports/iteration-02/docx-review-final2/` (generated, intentionally not staged).
- Article source remains external to this repository and was not published by this review.
