# FGA-01 cross-article review and implementation log

## Scope

- Branch: `FGA-01`
- Implementation commit: `8c09aefb04bd0ca65a68d112f589f879c6b6dca2`
- Tag: `fga01-v1`
- Article reviewed: `C:\ANGEL\Personal\Articles\FGA\🕵️ FGA 01 It's Alive, but It Does Nothing  🐶.docx`
- Reference material: the FGA master outline, the FGA-00 handoff, the FGA-01 source branch, and the existing Iteration 01 gate.
- Databricks profile: `fga`; boundary probe only.

The review preserved the historical FGA-01 contract: a real Academy-first walking skeleton that opens the application, exposes the spoiler-free training path, creates and starts an authoritative round, carries the case through the opening comic, survives refresh, and reaches an intentionally empty board. No FGA-02 evidence contract or later graph capability was added.

## Baseline failures and observations

The first baseline gate exposed the following:

1. The focused Iteration 01 product suite was otherwise healthy, but the full Python run had 36 tests and two failures in the shared worktree. The governance test reported `status=blocked` because later review artefacts from other branches were untracked in the common workspace. The clean detached QA run removed that workspace contamination and all 36 Python tests passed.
2. The boot test inspected `app.routes` for `fastapi.routing.APIRoute`. FastAPI 0.141 now represents included routers lazily as `_IncludedRouter`, even though the public OpenAPI contract and HTTP routes work. This was a brittle test assumption, not an application routing failure.
3. The first Vitest run failed all eight tests in three files because Node 26's jsdom environment did not expose `window.localStorage`; both the application session code and cleanup hook then failed.
4. A concurrent Playwright run, started alongside other frontend checks, failed once while multiple web servers were active and could not observe the expected post-refresh board message. The serial rerun passed, and the clean final gate's serial Playwright check passed.
5. An initial npm invocation from the repository root was not used for the final result because `package.json` lives under `apps/web`; the correct package directory was used for all frontend checks.

The pre-existing Iteration 01 article receipt did not contain numbered empty paragraphs. No broad DOCX cleanup was necessary.

## Corrections made

### Browser test harness

`apps/web/src/test/setup.ts` now supplies a small in-memory `Storage` implementation when Node 26 does not provide `window.localStorage`. Cleanup continues to clear the store after every test.

### Stable boot assertion

`tests/iteration_01/test_boot.py` now obtains route paths from the public `app.openapi()["paths"]` contract. This works with both the pinned FastAPI representation and the newer lazy included-router representation, and it tests what the branch actually promises instead of an internal object layout.

No production route, API contract, domain rule, persistence adapter or frontend navigation behaviour was changed.

### Article receipt and visual QA

The external DOCX was appended with a `Release Receipt` describing the bounded result, the two code/test corrections, the observed concurrency failure, the final evidence and the Databricks boundary. The source article remains external to this repository and was not published.

The prescribed `render_docx.py` workflow was attempted but could not find LibreOffice/`soffice` on this Windows host. Word COM exported the edited DOCX to PDF and the bundled `pdf2image` renderer produced page PNGs. All 48 rendered pages were inspected at 100%; the receipt occupies the final two pages and is legible. The fallback and its limitation are recorded rather than hidden.

## Final verification

The clean detached QA worktree ran `scripts/run_iteration_01_gate.py --report reports/iteration-01/gate-final.json`; its result was copied into this branch's `reports/iteration-01/gate.json` after verification:

| Check | Result |
|---|---|
| Python full suite | 36 passed in 290.40 seconds |
| Frontend typecheck | pass |
| Frontend component tests | 8 passed across 3 files |
| Playwright Academy journey | 1 passed |
| Production build | pass; 33 modules |
| DOCX visual QA | 48/48 pages inspected |
| Databricks boundary probe | pass; read-only |

The final gate is `fully_qualified: true` for the executable Iteration 01 checks. That status does not imply that the article has been published or that later graph/canonical-data capabilities exist.

## Databricks boundary evidence

After implementation commit `8c09aef`, profile `fga` ran:

```sql
SELECT 1 AS fga01_boundary_probe
```

against `sda_dev.sandbox` on warehouse `eded42c9d0a69b84`. The statement succeeded with one row containing `1`; statement ID `01f1e31b-1dd9-1abf-a43e-6d9263cff18b`. The full receipt is in [databricks-profile-fga-boundary-cross-review.json](databricks-profile-fga-boundary-cross-review.json).

The query was deliberately read-only. No Databricks tables, volumes, graph data, or publication state were changed. FGA-01 therefore claims a profile boundary probe, not canonical persistence or investigation qualification.

## Lessons learned

- Test contracts should observe public behaviour. Internal framework route representations are allowed to evolve.
- A Node runtime upgrade can remove browser primitives from jsdom; the shared test harness must make those assumptions explicit.
- Browser journeys should run serially when they share a fixed web-server port; a concurrent red test is evidence that the test process needs isolation, not a reason to hide the failure.
- Governance tests are sensitive to the cleanliness of the checkout. Cross-branch evidence must be run in a clean candidate worktree when the main workspace intentionally contains user artefacts.
- A walking skeleton earns its name by preserving identity and lifecycle from launch to board, not by accumulating impressive empty screens.
- The empty board is an honest boundary: it proves continuity, not investigation, evidence, graph analysis, scoring or fun.
- A Databricks connectivity probe is not a substitute for a qualified persistence or publication run.

## Audit trail

- Final gate: `reports/iteration-01/gate.json` at source commit `8c09aef`.
- Databricks receipt: `reports/iteration-01/databricks-profile-fga-boundary-cross-review.json`.
- Rendered QA: `reports/iteration-01/docx-review-render/` (generated, intentionally not staged).
- Clean QA worktree used for the final gate: `C:\Users\angel.alvarez\PycharmProjects\worktrees\fraud-graph-arena-fga01-qa`.
- Article source remains external to this repository and was not published by this review.
