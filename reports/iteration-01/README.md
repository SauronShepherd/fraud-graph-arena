# Iteration 01 implementation evidence

This directory records the checks executed while reviewing the Academy-first Iteration 01 branch. The final gate is in `gate.json`; the full failure-and-repair narrative is in [FGA01_CROSS_ARTICLE_REVIEW.md](FGA01_CROSS_ARTICLE_REVIEW.md).

The final clean QA worktree gate passed:

- Python suite: **36 passed**.
- Frontend typecheck: passed.
- Frontend Vitest: **8 passed across 3 files**.
- Playwright Academy journey: **1 passed**.
- Production build: passed (33 modules).
- The OpenAPI contract includes the Academy catalogue, `INTRO_PENDING` lifecycle, opening sequence and opening-completion endpoints.

The Playwright journey covers:

```text
Launch
→ Detective Academy
→ ACADEMY_001
→ opening page 1
→ opening page 2
→ refresh and retain page 2
→ complete opening
→ empty Academy board
→ refresh and retain the same training case
```

The final gate was executed from a clean detached QA worktree. Its frontend `node_modules` was a junction to the already-installed dependency tree; no source or generated files were shared or changed through that junction.
