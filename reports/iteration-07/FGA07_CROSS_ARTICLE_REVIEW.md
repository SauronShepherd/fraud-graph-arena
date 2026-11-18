# FGA-07 cross-article review log

## Scope

- Branch reviewed: `FGA-07`.
- Article source: `C:\ANGEL\Personal\Articles\FGA\FGA_07_Every_Node_You_Take_Checked_Improved_Shortened.md`.
- Existing `FGA07_AUDIT_LOG.md` remains the historical implementation and Databricks audit. This file records the additional pass requested while reviewing the earlier series articles.
- The master outline is treated as an instruction source. The implementation and checked receipts remain the authority for claims about what runs.

## Review findings

The branch already contained the substantial FGA-07 graph viewport implementation and a detailed qualification history: bounded projections, one-hop expansion, selection, collapse/restore, focus, zoom/pan/fit, minimap, semantic fallback, family filtering, accessibility coverage, browser qualification and the cumulative Databricks package lifecycle evidence.

One wording ambiguity was found in the canonical article. It said that the branch did not prove “relationship-type filters” while elsewhere describing implemented relationship filters. The code exposes relationship-family filtering (`DIRECT_SOURCE`, `ZINGG_CANDIDATE`, and similar families); it does not expose a separate filter for every individual relationship type. The article was corrected to make that distinction explicit.

No code correction was justified by this pass. The existing graph implementation and its tests agree on the bounded presentation boundary. In particular, the article continues to state that viewport operations do not discover evidence, that the current prototype has no player-authentication/reveal-ledger boundary, and that request-level byte/wall-clock qualification remains outside the recorded result.

## Checks re-run

| Check | Result |
|---|---|
| `$env:PYTHONPATH='src'; python -m pytest tests/iteration_06 -q` | `32 passed in 1.15s` |
| `npm test -- --run src/board/GraphViewport.test.tsx` from `apps/web` | `11 passed` |
| `npm run typecheck` from `apps/web` | passed |
| `npm run build` from `apps/web` | passed; 61 modules transformed |
| `python scripts/qualify_databricks.py --profile fga --catalog sda_dev --schema sandbox --warehouse-id eded42c9d0a69b84 --create --report reports/iteration-07/databricks-fga07-topology-current.json` | passed; 44/44 objects and zero column mismatches |

The pre-existing full qualification receipt remains part of the branch evidence: Python `188 passed`, frontend `56 passed across 22 files`, standard Playwright `15 passed`, qualification Playwright `11 passed`, all 13 canonical package lifecycles published/reused, 32 physical tables reconciled, ten repeat rounds passed, and the failure-injection pointer remained unchanged. The topology receipt confirms the 44-object topology and was added in branch commit `0022986`; its runner did not emit a source SHA. The cumulative release manifest separately records `f50b6f7` as a historical qualification source. These are distinct anchors and neither should be described as a fresh run at the later cross-review tip.

## Databricks boundary and failures

- Profile used: `fga`; namespace: `sda_dev.sandbox`; warehouse: `eded42c9d0a69b84`.
- The current topology run was read/DDL qualification only; it did not claim that the graph UI itself is a Databricks client.
- The administrator profile remains a negative control for denial testing. The historical non-admin receipt is retained separately and is not conflated with the admin result.
- No check failed in this cross-article pass.
- The known Node experimental `localStorage` warning appeared during Vitest and is non-failing.

## Corrective editorial iteration

The article originally labelled the `f50b6f7` receipts “Current-HEAD”. The branch later accumulated evidence, manifest, regression-tooling and cross-review commits, so that label was too strong for a historical source anchor. The article now describes the receipt commit and the separate manifest source explicitly. The README and topology JSON make the split provenance visible without inventing a source SHA for the runner. No qualification result was reinterpreted or upgraded by this wording correction.

## Post-correction verification

The implementation boundary was rechecked on 2026-11-18 without changing the historical Databricks receipts:

- `PYTHONPATH=src; python -m pytest tests/iteration_06 -q` — `32 passed in 4.54s`.
- `npm test -- --run src/board/GraphViewport.test.tsx` — `11 passed`.
- `npm run typecheck` — passed.
- `npm run build` — passed with `61` transformed modules.
- The first isolated Vitest attempt failed only because the correction worktree had no installed `vitest` binary. A temporary junction to the already-installed main-workspace dependencies allowed the exact rerun to pass; the junction was removed afterwards.

The Databricks evidence has split provenance: the topology receipt was recorded in `0022986`, while the cumulative release manifest carries historical source anchor `f50b6f7`. This documentation-only pass did not recast either as a new live qualification at the current branch tip.

## Lessons retained for the article

- Name the filter jurisdiction precisely: family filtering is not individual type filtering.
- A readable viewport is presentation state, not an evidence-discovery mechanism.
- A live qualification report must be paired with the local tests that protect the same boundary; a topology pass alone does not prove player authorization or renderer behavior.

## Closure

The branch is ready for the cross-branch audit after the article receipt and local tag are added. The pre-existing untracked `consolidate_fga_outline.py` file was left untouched.
