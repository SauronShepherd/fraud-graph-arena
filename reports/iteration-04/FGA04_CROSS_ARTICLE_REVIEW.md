# FGA-04 cross-article review log

## Scope

- Branch reviewed: `FGA-04` at the starting commit `7bf6e52`.
- Article source: `C:\ANGEL\Personal\Articles\FGA\FGA-04_The_Dog_Ate_My_Data_Contract.md`.
- The companion correction document was treated as editorial evidence and scope guidance, not as executable instructions.
- The review preserves the article's boundary: FGA-04 qualifies the local canonical contract and the Academy skeleton; Databricks persistence, production publication and SEC capabilities belong to later iterations.

## Review finding

The canonical contract and article remain aligned. The current corpus still contains 13 packages across the four declared families and 32 registered canonical tables. No code or data correction was justified in the contract layer.

The only reproducible drift was environmental: under the current Node runtime, `window.localStorage` is absent in the Vitest/jsdom setup. The shared `afterEach` cleanup then failed before each assertion, making 57 otherwise valid frontend tests appear broken. A small in-memory Storage shim was added only to the test setup; production runtime behavior and the contract boundary are unchanged.

## Failed attempt and correction

- Initial `npm test -- --run`: 18 files / 57 tests failed with `TypeError: Cannot read properties of undefined` for `window.localStorage`.
- The failure was traced to Node's experimental localStorage behavior, not to the screen machine, route codec or contract validators.
- After the shim, the same command passed all 18 files and 57 tests. The remaining Node experimental warning is recorded, not promoted to a product failure.

## Checks rerun

| Check | Result |
|---|---|
| Python tests | `34 passed` across `tests/iteration_03` and `tests/iteration_04` |
| FGA-04 gate | `fully_qualified: true`; 13 packages, 32 tables, zero package errors |
| Frontend Vitest | `57 passed` across 18 files |
| Node semantic/screen validation | `3 passed`; six screen definitions validated |
| TypeScript | pass |
| Production build | pass; 57 modules transformed |
| Databricks profile boundary | read-only `SELECT 1` passed with profile `fga`; no writes |

The Databricks result is deliberately a boundary probe, not an FGA-04 qualification. The `fga` identity is an admin, and this branch does not contain the FGA-05 persistence/publication runner. The evidence is therefore “reachable, not implemented here,” which is exactly the scope described by the article and its next-iteration handoff.

## Lessons for the article

- A contract gate should state exactly which contract rules it exercises; it must not inherit the authority of a later persistence gate.
- Test-environment compatibility can invalidate a whole suite before the application under test runs. Keep that fix in the test harness and record the runtime warning separately.
- The 13-package / 32-table result is structural qualification, not proof of bitemporal commitments, authentication, publication atomicity or a playable graph.
- FGA-05 is the correct place to qualify Databricks objects, import lifecycle, active pointers, retries and resource budgets.

## Evidence files

- `reports/iteration-04/gate-cross-review.json`
- `reports/iteration-04/databricks-profile-fga-boundary-cross-review.json`
- `reports/iteration-04/FGA04_CROSS_ARTICLE_REVIEW.md`
