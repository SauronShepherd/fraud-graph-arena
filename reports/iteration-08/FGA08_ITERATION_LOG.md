# FGA-08 review and iteration log

## Scope and instruction boundary

- User task: re-review the previous FGA articles on their respective branches, iterate the article and implementation, run the relevant tests, qualify Databricks with profile `fga`, and retain the complete implementation/test history for later lessons learned.
- This branch: `FGA-08`, based on the existing FGA-07 line.
- Article source: `C:\ANGEL\Personal\Articles\FGA\FGA_08_Bring_Me_the_Usual_Suspects_Checked_Improved_Shortened.md`.
- The master outline is an instruction source for the article content; it is not a substitute for executable evidence. Claims below are restricted to what the branch actually implements.

## Initial review

The implementation already provided the intended FGA-08 slice: a typed manual hypothesis command for the active Academy T02 projection, durable persistence, idempotent retries, same-key conflict detection, a command history, and the React form with graph-selection shortcuts. The service validates active-round status, case eligibility, distinct subjects, the allowlisted relationship types, and membership in the canonical T02 graph. The command records zero charged credits and no revealed records.

The review found no justified code correction in that bounded slice. The actionable gaps were release-traceability gaps:

1. The article explained the playable slice and its limits but did not include a near-end runnable release receipt with the exact branch, tag, test commands and live qualification result.
2. The checked-in Databricks receipt was historical and pointed at an older source commit. It needed a current read-only run before this branch could be used as a reproducible teaching example.
3. The branch had no local immutable release tag for the reviewed code state.

## Changes made

- Refreshed `databricks-fga08-investigation-boundary.json` from the `fga` profile against `sda_dev.sandbox`, using warehouse `eded42c9d0a69b84` and case `ACADEMY_T02`.
- Added this log so failures, boundaries and successful checks are preserved with the implementation.
- Added a release receipt to the article immediately before its source-code link. The receipt deliberately distinguishes the focused FGA-08 regression, frontend checks, and Databricks source-boundary qualification from unsupported provider/evidence claims.
- Added local tag `fga08-v1` to the qualified implementation commit `d2865e2813cb9393d4888a6676ea4fe100458aa3`.

## Executed checks and outcomes

| Check | Outcome |
|---|---|
| `$env:PYTHONPATH="src"; python -m pytest tests/iteration_08 tests/iteration_06 -q` | `44 passed in 5.62s` |
| `$env:PYTHONPATH="src"; python -m pytest -q` | `200 passed in 10:59` (existing full-branch receipt, code unchanged during this editorial iteration) |
| `npm run typecheck` from `apps/web` | passed |
| `npm test -- --run` from `apps/web` | `59 passed across 23 files`; Node emitted the known experimental `localStorage` warning only |
| `npm run build` from `apps/web` | passed; Vite transformed 61 modules |
| `python -m compileall -q src tests scripts` | passed |
| `git diff --check` | passed |
| `python scripts/qualify_investigation_boundary.py --profile fga --catalog sda_dev --schema sandbox --warehouse-id eded42c9d0a69b84 --case-id ACADEMY_T02 --report reports/iteration-08/databricks-fga08-investigation-boundary.json` | passed; read-only; 20 records, 21 relationships, zero dangling endpoints, zero forbidden columns |

The Databricks receipt records active publication `ACADEMY_T02`, version `3.0.0-canonical.1`, snapshot `2026.07.19.1`, and source commit `d2865e2813cb9393d4888a6676ea4fe100458aa3`. The warehouse was stopped after qualification. The check validates the source publication boundary only; it does not claim that manual hypotheses are written into Databricks.

## Failed or non-applicable checks

- No check failed during this review.
- A full provider-backed investigation run is not applicable to FGA-08: the branch intentionally has no quote, debit, provider dispatch, Zingg, Genie, reveal settlement, player identity, evaluator or submission flow.
- The article's earlier `T5` wording remains explicitly marked as a non-existent fixture; the tested case is the published Academy T02 projection.

## Lessons learned captured for the article

- A playable control can be useful before it is an evidence-producing investigation, provided the UI, API and article state that boundary consistently.
- Idempotency and durable history deserve tests even when an action has no financial or visibility side effect.
- A live Databricks check must be tied to the exact qualified source commit and must say whether it validates data publication or the application behavior itself.
- A release tag and a near-end runnable receipt make the article auditable without asking the reader to infer which historical run supports a claim.

## Closure state

The FGA-08 branch is ready for the cross-branch audit. The code slice is unchanged after review; the iteration adds current evidence, an article receipt, and traceability. The pre-existing untracked `consolidate_fga_outline.py` file was intentionally left untouched.
