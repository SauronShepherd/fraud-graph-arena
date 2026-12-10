# FGA-20 implementation log — Nothing Compares 2 MVP

## Scope and authority

- Implementation branch: `FGA-20`, based on the final FGA-19 implementation branch. Functional implementation commit: `7ee240d0149ac0983c8113068e7efbbdc8415c18`; implementation/media and visual-audit revision: `f8c8790`; final receipt/documentation revision: `de42080`.
- Article branch: `main` in the `angelic-articles` checkout. Current full-series editorial/publication commit: `7497778`.
- Assets branch: `main` in the `angelic-assets` checkout. Current publicly reachable FGA-12–20 artwork commit: `46dcfa56d67b92bba3c6faf8c54bc93d09c83427`.
- The Master Series Outline is authoritative and names this retrospective FGA-20. The older Development outline labels the same retrospective block FGA-19; the discrepancy is recorded rather than silently renumbering the series.
- FGA-20 is a retrospective and acceptance article. It adds a release-level evidence contract and report, integrates the complete legacy media inventory, and adds visual/exploratory coverage; it does not claim that the Databricks boundary executed a graph engine.
- The article claims only behaviour represented in this branch or in a stored test/qualification receipt. The FGA-20 delta is the acceptance contract, reproducible report, media integration, focused tests and article evidence trail.

## Branches created before implementation

| Repository | Branch | Base | Remote status |
| --- | --- | --- | --- |
| `fraud-graph-arena` | `FGA-20` | `origin/FGA-19` | Created and pushed before code changes |
| `articles` | `FGA-20` | `origin/FGA-19` | Created and pushed before article changes |
| `angelic-assets` | `FGA-20` | `origin/FGA-19` | Created and pushed before artwork changes |

## What was implemented

1. Added `contracts/retrospective/fga20-mvp-acceptance.schema.json`, a strict report contract for plan-versus-reality, the qualified player journey, measurable outcomes, exclusions, next-season hypotheses and the final verdict.
2. Added `scripts/qualify_fga20_mvp.py`, which validates the FGA-19 release manifest, consumes the read-only Databricks receipt, reruns the Academy validation runner, validates all local case packages, cross-checks the public boundary and writes a schema-validated FGA-20 acceptance report.
3. Added three FGA-20 tests covering the report schema and pass status, the local/remote boundary, and explicit unmeasured questions and next-season hypotheses.
4. Added the final report at `reports/iteration-20/fga20-mvp-acceptance-current.json`.
5. Added the article ↔ implementation matrix and this implementation log so every material article claim points to code and evidence.
6. Added the newspaper cover and final case-file infographic in the assets branch, pinned to the exact artwork commit from the article.
7. Added the direct, unlisted article route and kept the series publication conventions intact.
8. Imported and hashed the complete `fraud-graph-arena-old` media inventory: 174 PNG images, 60 MP3 tracks and the approved development license record. The registry expands the case-specific opening/ending material where it exists, keeps branch/debrief/prop art explicit, and records where A4 and V1–V3 use the shared historical scene library because case-specific comics do not exist in the old repository.
9. Added optional, player-triggered audio controls and release-manifest units for both the narrative registry and all shipped legacy media. No soundtrack starts without an explicit player action.
10. Added a 15-test human-speed visual suite and a novice exploratory journey covering invalid-route recovery, transcript/audio controls, reload/backtracking, unavailable tools, invalid hypothesis state, repeated graph analysis, an empty submission, browser decoding of all 174 images and serving of all 60 MP3 files.

## Iteration and failure ledger

### Baseline and branch discipline

- The previous FGA-19 release was inspected before branching. Its final receipts remain the inherited baseline: `313 passed` in the full Python regression, `27` frontend files/`71` tests, `18` browser E2E tests, container startup smoke and the read-only Databricks qualification.
- FGA-20 branches were created and pushed in all three repositories before implementation. No previous branch was renamed, reused or overwritten.
- The full-series editorial pass preserves the established noir opening, Parts I–VIII, `Next in the Series`, `Source Code` and the numbered image pair. It removes implementation-only release receipts, arrest/case-closure boilerplate and branch references from the published narrative; those facts remain in this log and the machine-readable reports. FGA-20 itself retains four separators, twelve H2 headings, thirty H3 headings and no fenced snippets.

### Acceptance implementation

- The first report was generated against the FGA-20 functional revision and validated as `pass`.
- The first report pointed at the inherited FGA-19 Databricks receipt. FGA-20 keeps that receipt under its evidence path but labels it as inherited baseline evidence; the report never treats it as a fresh FGA-20 cloud run.
- The regenerated local release pair is `fga20-local.5`: its manifest and acceptance report seal source revision `f3d799ef05c6601f2e95a1267e174557d721924a`, the implementation revision used to run the final local qualification. The later receipt commit only materializes those generated reports and does not change the qualified code path.
- The report deliberately separates local player-journey evidence from the remote public data boundary. `actual_engine_run=false`, `truth_source_queried=false` and `databricks_read_only=true` remain explicit.
- The latest local Academy qualification returned `PASS`, twelve scenarios, a passing complete game loop, fourteen local package smoke journeys, persistence recovery and idempotent replay. The current receipt records `28368.65 ms`; execution time is environment-dependent and is not presented as an SLO or a player-facing latency claim.

### Databricks qualification

- Command run from this branch:

  `python scripts/qualify_fga19_release.py --profile fga --catalog sda_dev --schema sandbox --warehouse-id eded42c9d0a69b84 --manifest reports/iteration-19/fga19-release-manifest-current.json --report reports/iteration-20/databricks-fga20-public-boundary-current.json`

- Inherited receipt result: `PASS`; profile authentication succeeded; thirteen canonical packages passed active-publication, snapshot, count, endpoint and safe-column checks; the query policy remained `SELECT`-only; no protected truth was queried; no mutation was performed; no real graph-engine execution was claimed. The daily 2026-12-04 renewal attempt failed before any query because the `fga` refresh token is invalid; its receipt records `truth_source_queried=false`, `actual_engine_run=false` and `package_count=0`.
- The remote receipt reports `35,874` public-boundary records and `80,349` relationships across the thirteen qualified packages. The smallest case has ten records/fourteen relationships; the largest has `9,537` records/`25,112` relationships.
- The FGA-20 acceptance report consumes this receipt and cross-checks its status, profile, read-only boundary, forbidden columns and package results.

### Test runner findings and repair

- The new FGA-20 test file passed independently: `3 passed in 0.29s`.
- The inherited FGA-19/FGA-18/OpenAPI focused set passed with the FGA-20 tests when the third-party `pytest-randomly` plugin was disabled: `20 passed in 2.37s` on the final run. The default randomized combined invocation exited without a failure summary after thirteen dots; the tests themselves passed independently and in the deterministic focused invocation. This is recorded as a runner/plugin interaction, not hidden as a product failure.
- A default full backend run collected `316` tests but terminated while the inherited narrative-package validator was validating the large case packages. The process ended with exit code `-1` and no assertion traceback. `faulthandler` snapshots showed the existing validator inside CSV receipt counting, SQL lexical validation and safe-projection scanning; no FGA-20 assertion failed.
- A detached per-package diagnostic confirmed zero validation errors for every package reached, including `senior-crypto-kennel-long-con` and `senior-love-leashes-offshore`. The FGA-20 acceptance runner subsequently completed the complete fourteen-package local regression with `status=PASS`, `errors=[]` and a passing persistence probe.
- The historical focused receipt remains useful as a baseline, but the current branch delta is now covered by the complete `326 passed` backend run, the current frontend/visual suites and the acceptance runner. The legacy media and release-manifest changes are therefore not being justified solely by an inherited receipt.

### Article worktree and editorial corrections

- The first article-worktree content check found no installed Node dependencies. `npm ci` installed the lockfile dependencies. npm emitted the environment notices already seen in prior series articles: five audit vulnerabilities (`4 moderate`, `1 high`) and install-script notices for optional tooling. No `audit fix` was applied because changing the dependency graph is outside the article scope; the notices remain recorded here.
- The first reading-time estimate was `16`; the frontmatter was corrected to `17` after the article was edited. The article remains below the twenty-minute requirement.
- Final structural comparison: `4` separators, `12` level-two section headings, `30` level-three subsection headings and `0` fenced code blocks. The opening remains three short italic paragraphs, matching the established series rhythm.
- The article uses inline backticks for code identifiers, keeps the noir detective narration and dry canine humour, and reserves technical claims for the implementation/evidence matrix.
- The direct route is `/fga/20-nothing-compares-2-mvp/`; the article is unlisted from the homepage catalogue, as with the preceding release-by-release articles.
- The publication gate keeps FGA 11–20 out of the homepage catalogue and sitemap while retaining direct routes. The rebuilt static site asserted that all ten direct routes exist and none appears in either index.

### Artwork and asset verification

- The newspaper cover is `images/articles/fga/20-nothing-compares-2-mvp/1-v3.png`; the final infographic is `.../2-v2.png`.
- Both images use the established dark sepia/charcoal newspaper and case-file visual language, restrained brightness, the Spanish Water Dog detective and the FGA-20 acceptance theme.
- The FGA-20 raw GitHub URLs pinned to `46dcfa56d67b92bba3c6faf8c54bc93d09c83427` returned HTTP `200` with `image/png`. The full article sweep found 45 unique angelic-assets URLs and no failing asset URL. An earlier local-only artwork revision returned `404`; all FGA-12–20 article image references now use the public pinned revision.

### Daily review — 2026-12-04: complete legacy media and novice play

- The legacy repository was inspected without modifying it: `images` contains 174 PNG files and `audios/songs` contains 60 MP3 files plus the licence record. The current build imports all 174 PNGs and all 60 source MP3s, with trimmed URL-safe names, SHA-256 receipts and explicit case/branch roles in `config/narrative/legacy-media.v2.json`; five pre-existing aliases remain in the UI tree, making 65 physical MP3 files.
- The visual pass checked the path selector, all four case selectors, opening and closing images, transcripts, optional audio reachability, board entry, evidence selection, analysis, submission, resolution and return-to-catalogue for all thirteen canonical cases. It ran at a 220 ms human-action pause, attached screenshots to every journey and decoded every imported image in a browser contact sheet; every archived MP3 was fetched successfully.
- The exploratory pass deliberately used a malformed route, disabled navigation, transcript/audio toggles, reloads, backtracking, repeated graph actions, an invalid hypothesis state and an empty accusation. It still reached a public receipt with no browser exceptions.
- The first full browser regression exposed a test defect: `MADDOG` had two opening panels after the media import, while the inherited test tried to enter from page one. The test now waits for the rendered progress indicator and advances every opening panel before entering the board.
- The first full backend regression exposed a governance defect introduced by the new registry: the narrative registry had no owner/reviewer assignment. `config/governance/owners.yaml` now covers `config/narrative/**`, including `legacy-media.v2.json`.
- The release manifest now seals both the v2 narrative registry and the complete 174-image/60-source-audio legacy media tree plus five aliases. The current local manifest has eight immutable units and validates successfully.
- Current local receipts after those repairs: `326 passed` Python tests, `75 passed` frontend unit tests in 27 files, `47 passed` Playwright tests, typecheck pass and production build pass. The focused release/media check is `13 passed`.

### Daily Databricks attempt — 2026-12-04

- Command: `python scripts/qualify_fga19_release.py --iteration FGA20 --profile fga --catalog sda_dev --schema sandbox --warehouse-id eded42c9d0a69b84 --manifest reports/iteration-20/fga20-release-manifest-local-current.json --report reports/iteration-20/databricks-fga20-public-boundary-daily-20261204.json`.
- The local eight-unit manifest passed. The `fga` profile did not authenticate: its refresh token is invalid and the CLI requested `databricks auth login --profile fga`. Consequently `truth_source_queried=false`, `actual_engine_run=false`, `package_count=0`, and no cloud query or mutation was performed.
- The inherited FGA-19 read-only receipt remains historical evidence for the unchanged public boundary. It is not relabelled as today's FGA-20 run; the daily cloud boundary is explicitly blocked until the profile is re-authenticated.

## Final receipts

| Area | Receipt |
| --- | --- |
| FGA-20 acceptance tests | `20 passed` in deterministic focused run; the three new FGA-20 tests pass independently |
| Current backend regression | `326 passed` in `python -m pytest -q` |
| Local Academy | `PASS`; 12 scenarios, complete loop, 14 package smoke journeys, persistence and idempotent replay |
| Databricks | Inherited FGA-19 receipt: profile `fga`, `PASS`, 13 packages, read-only `SELECT` boundary; daily renewal blocked by invalid refresh token |
| Case shape | 35,874 records and 80,349 relationships in the qualified public boundary |
| Current frontend/runtime | 27 files/75 unit tests, 47 browser E2E tests, 15 human-speed media journeys, 1 novice exploration, typecheck and build pass |
| Legacy media | 174 PNGs and 60 imported MP3s plus 5 existing aliases (65 physical files), hashed/served and covered by an eight-unit local release manifest |
| Article | 17-minute frontmatter, 4 separators, 12 H2 headings, 30 H3 headings, no fenced snippets |
| Artwork | `1.png` and `2.png` available from the pinned FGA-20 asset commit |

## Deliberate non-claims

- The article does not claim production-scale performance, concurrency, retention, multi-region recovery, reader engagement or operational staffing cost.
- The article does not claim that Databricks executed GraphFrames, Zingg, runtime no soportado or protected truth for this MVP receipt.
- The article does not claim that a retrospective is a new feature; FGA-20 implements the acceptance report and evidence contract that make the retrospective reproducible.
- The article does not hide the runner/plugin interaction or npm audit notices behind an artificial claim of a perfectly clean environment.
