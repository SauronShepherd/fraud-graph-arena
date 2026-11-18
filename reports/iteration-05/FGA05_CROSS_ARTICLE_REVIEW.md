# FGA-05 cross-article review log

## Scope

- Branch reviewed: `FGA-05`.
- Article source: `C:\ANGEL\Personal\Articles\FGA\FGA_05_One_Schema_One_Hundred_Tables_Zero_Patience_Checked.md`.
- Implementation tag: `fga05-v1` at commit `e6bafd5cb48e61c0d16d84c84a441ea827c77e6c`.
- Master outline and the published FGA sequence were treated as editorial constraints: shared canonical contract, evidence-led qualification, bounded claims, and a detective narrative with the failure left visible.
- Databricks evidence was isolated to `sda_dev.fga05_cross_review_20261118` with profile `fga` and warehouse `eded42c9d0a69b84`. The shared `sda_dev.sandbox` namespace was not used for the destructive/repeat qualification.

## What the review found

The article's central claim remains correct: a shared canonical model does not by itself create a bounded persistence lifecycle. The implementation now makes that boundary executable. The review also found two stale or misleading technical details and one real lifecycle defect:

1. T3's two `record_attributes.csv` projections contained timezone-offset and interval-shaped values in strict `TIMESTAMP` fields. They were normalized to the explicit UTC instant `2026-04-01T03:30:00Z`; `coverage_window` is represented as a `STRING` interval, and the manifests and `SHA256SUMS.txt` were refreshed.
2. The local validator rejected legitimate `MENTIONS` relationships to external claim entities such as `CE-0002`, while the Databricks validator already allowed that bounded exception. The validators now agree, and S3 is covered by a regression test.
3. The live bulk runner treated an orphan `CANDIDATE` publication as a successful reuse. `CEO_BARKED_TWICE` exposed this because it had a candidate row but no active pointer. The runner now removes candidate rows and the candidate ledger entry before retrying the package. A successful rerun restored 13 active pointers.

## Failed attempts and useful friction

- The first call to the historical all-package runner used `--package-workers 2`; that version did not support the option and exited with its usage error.
- A run against the shared `sda_dev.sandbox` namespace reached an immutable snapshot conflict: an existing `BONE_LEDGER` publication had a different digest. This was correctly treated as a no-overwrite boundary, not repaired by deleting shared data.
- The historical runner then failed to stage packages because the disposable volume did not exist. After creating the explicitly named volume, the sequential run progressed through P2 but had no transfer timeout, retry policy or progress boundary. It was stopped intentionally rather than left hanging.
- The hardened runner uploads registered files individually, creates staging directories explicitly, applies per-file timeouts and retries, and can qualify packages concurrently. The first hardened all-package report passed 13/13, but the row-count audit caught the orphan candidate described above. That audit failure was the correction trigger; it was not hidden behind the green package report.
- An early repeat run using the old runner was interrupted because its `CANDIDATE` reuse path could append data without activation. It is recorded as an invalidated attempt, not as qualification evidence. The corrected repeat was run from scratch after the candidate was repaired.

## Checks rerun

| Check | Result |
|---|---|
| Canonical package validator | `13 packages`, `valid: true` after the T3 normalization |
| Local FGA-05 Python suite | `83 passed` (`tests/iteration_04 tests/iteration_05`) |
| Local gate | `pass`; 13 packages, 130 local runs, 13 publications, topology 44 |
| Frontend test suite | `31 passed` across 17 files; the Node localStorage shim, standalone runtime fallback and navigation dependency loop were corrected |
| Frontend typecheck/build | pass; production build completed with 59 modules |
| Compile/diff hygiene | `compileall` pass; `git diff --check` pass |
| Databricks topology, final SHA | `pass`; 44/44 objects, no missing/extra objects or column mismatches; source SHA `e6bafd5...` |
| Databricks all packages | `pass`; 13/13 packages, package workers 4 |
| Databricks active row counts | `pass`; 32/32 physical tables match the local corpus and publication/run totals are coherent |
| Databricks repeat qualification | `pass`; 10 attempts × 13 packages, 0 failures, all exact reuses after repair |
| Databricks resource inventory | `pass`; 44 tables, 7 views, 0 temporary objects, within budget |
| Controlled failure injection | `pass`; a deliberately failed run left the active publication pointer unchanged and did not become active |
| Security negative control | `not_qualified`; profile `fga` is an admin identity, so it cannot prove denied access |

The live topology, all-package, count and repeat reports were rerun after the implementation commit. The failure-injection receipt was produced immediately before that commit; its code path was unchanged by the final local-validator alignment. The local gate correctly reports `closure_allowed: false` because the historical `unified-audit-current.json` still carries the previous source SHA. That is evidence bookkeeping, not a live qualification failure.

The article receipt was subsequently tightened to preserve this distinction: the operational checks are green, but the formal immutable closure gate remains open. `gate-cross-review.json` records `status: pass`, `closure_allowed: false`, `qualified_source_sha: 1e510e4...`, and `live_databricks: not_qualified`; the implementation evidence cited by the article is tagged `fga05-v1` at `e6bafd5...`. The security limitation is independent: an administrative `fga` profile cannot prove denied access.

## Corrective editorial iteration

The first receipt used “re-qualified” without making the formal-closure distinction visible in the article itself. The article now says “operational evidence was re-run” and labels the formal closure status explicitly. No implementation code or qualification result was changed by this correction; it only prevents a green operational table from being read as an immutable release seal.

## Post-correction verification

The correction was rechecked on 2026-11-18 without changing the implementation tag or the live receipts:

- The first isolated Python invocation omitted the branch's `src` path and failed during collection with 21 import errors. Repeating the same suite with `PYTHONPATH=src` produced `83 passed in 272.41s`.
- The first isolated Vitest invocation had no `apps/web/node_modules` and failed with `vitest` not recognized. The already-installed dependency tree from the main workspace was exposed through a temporary junction for the audit only; the junction was removed after the run. Vitest then produced `31 passed` across `17` files.
- `npm run typecheck` passed and `npm run build` passed with `59` transformed modules.
- The machine-readable gate still reads `status: pass`, `closure_allowed: false`, `qualified_source_sha: 1e510e4...`, and `live_databricks: not_qualified`, exactly as the article now explains.

These are environment/setup lessons, not implementation regressions. The branch's formal closure remains intentionally open until its evidence lineage is regenerated against the reviewed source.

## Lessons for the article

- A green package loop is not enough: active-pointer counts must be compared with the local corpus.
- `CANDIDATE` is neither `ACTIVE` nor a safe reuse. Recovery must clean and retry, or validate and activate explicitly.
- An immutable snapshot conflict is a protection mechanism. The correct response is an isolated namespace or an explicit migration, never an overwrite in shared development data.
- File-by-file transfer with bounded retries is less glamorous than recursive copy, but it gives the qualification a failure boundary.
- Local and SQL validators must share the same external-reference rules; otherwise the “same” package can pass one gate and fail another.
- An admin profile can qualify topology and lifecycle behavior, but it cannot qualify row-level denial. Those are separate badges.

## Evidence files

- `reports/iteration-05/canonical-package-validation-cross-review.json`
- `reports/iteration-05/databricks-topology-cross-review.json`
- `reports/iteration-05/databricks-all-packages-cross-review.json`
- `reports/iteration-05/databricks-row-counts-cross-review.json`
- `reports/iteration-05/databricks-repeat-cross-review.json`
- `reports/iteration-05/resource-inventory-cross-review.json`
- `reports/iteration-05/failure-injection-cross-review.json`
- `reports/iteration-05/security-cross-review.json`
- `reports/iteration-05/gate-cross-review.json`
