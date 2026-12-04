# Fraud Graph Arena — FGA-08

This checkout is the historical `FGA-08` snapshot of Fraud Graph Arena. It is retained as a reproducible milestone and is not the final release line. The final package-driven MVP is maintained on `FGA-20`.

## Scope boundary

- This branch contains only the implementation, tests and receipts available at the `FGA-08` milestone.
- Later FGA iterations are not implicitly present here, even when a shared file name or older README suggests otherwise.
- The code and tests in this checkout are authoritative for this snapshot; a current FGA-20 result must not be back-projected onto this branch.
- Any Databricks receipt committed here is historical, read-only evidence for this branch and does not qualify the current release.

## Verify this snapshot

Install the Python test dependencies and run the branch-scoped checks:

```text
python -m pip install -e ".[test]"
python -m pytest -q

cd apps/web
npm ci
npm run typecheck
npm run test
```

Run the branch-specific scripts under `scripts/` and inspect the receipts under `reports/` when reproducing this milestone. Do not treat a missing receipt as proof of a later capability.

## Current release line

Use `FGA-20` for the current full-game claim: package-driven cases, four difficulty paths, the complete player loop, current release bindings and the latest local qualification evidence. This historical branch remains useful for understanding how that result was built, but it is not a substitute for the final branch.

