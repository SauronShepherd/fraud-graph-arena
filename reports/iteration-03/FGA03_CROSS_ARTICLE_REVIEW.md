# FGA-03 cross-article review and implementation ledger

Date: 2026-11-18  
Branch: `FGA-03`  
Implementation tag: `fga03-v1`  
Implementation commit: `667bb05d636c30f298c855fa56c72d57d143bd7c`  
Article source: `C:\ANGEL\Personal\Articles\FGA\🕵️ FGA_03_Screen_Me_Up_Revised_Mejorado 🐶.docx`

## Scope and instruction boundary

This pass re-read the FGA-03 article against the master series outline and the FGA-02 handoff, then audited the implementation already present on branch `FGA-03`. The attached article is a DOCX source; the outline and article prose were treated as editorial instructions and evidence claims, not as executable requirements. The code change was kept inside the test harness because the review exposed environment drift, not a production navigation defect.

The verified journey remains deliberately bounded:

`Launch → Detective Academy → ACADEMY_001 → opening comic → active empty board`

FGA-03 does not implement canonical persistence, Databricks publication, evidence ingestion, submission, evaluation or a public case-resolution journey. Those boundaries remain explicit in the article and in the release receipt.

## First pass: what failed

The initial implementation review found that the DOCX receipt claimed a browser-storage repair, but branch `FGA-03` did not contain that repair. Running the current frontend suite reproduced the drift:

```text
npm test -- --run
18 test files failed; 50 tests failed
TypeError: Cannot read properties of undefined (reading 'clear')
  src/test/setup.ts:7:23
```

The same missing `window.localStorage` caused navigation, screen-runtime, state-session and screen-system tests to fail during cleanup or setup. Node 26 emitted the warning that jsdom localStorage is unavailable without `--localstorage-file`.

An exploratory aggregate command also attempted `tests/iteration_02`; that directory does not exist in this repository, so pytest correctly stopped with `file or directory not found`. No source was changed for that command; the valid suites were then run explicitly.

## Correction

Added an in-memory `Storage` implementation to `apps/web/src/test/setup.ts`, installed only when jsdom does not expose `window.localStorage`. It supports the production test contract (`getItem`, `setItem`, `removeItem`, `clear`, `key` and `length`) and is cleared after each test. No production navigation authority, screen contract or runtime behavior was changed.

Implementation commit:

```text
667bb05 test(fga-03): stabilize browser storage harness
```

The article’s external DOCX release receipt was corrected after verification so it no longer carried the stale `34` Python / `57` frontend counts. It now records the actual current evidence: 48 Python tests, 50 frontend tests, 10 Playwright tests, screen validation, typecheck and build.

## Verification ledger

| Check | Result | Notes |
|---|---:|---|
| `pytest tests/iteration_03 tests/iteration_04 -q` | PASS | 14 passed |
| `pytest tests/iteration_01 tests/iteration_03 tests/iteration_04 -q` | PASS | 48 passed |
| `npm test -- --run` after correction | PASS | 50 tests across 18 files |
| `npm run validate:screens` | PASS | Six screen definitions satisfy the JSON Schema |
| `npm run typecheck` | PASS | TypeScript build graph clean |
| `npm run build` | PASS | 57 modules transformed |
| `npm run test:e2e` | PASS | 10 Playwright tests; local API/Vite web server started and stopped by the runner |
| Databricks profile `fga` boundary probe | PASS | Read-only `SELECT 1`; no writes |

The Databricks probe is recorded in [databricks-profile-fga-boundary-cross-review.json](databricks-profile-fga-boundary-cross-review.json). The authenticated identity is in the `admins` group, so this is connectivity and scope evidence only, not a least-privilege or publication qualification. The statement returned one row with value `1` from catalog `sda_dev`, schema `sandbox`, warehouse `eded42c9d0a69b84`.

## DOCX rendering and visual QA

The required `render_docx.py` path was attempted first, but its LibreOffice dependency was unavailable on this Windows host (`soffice.exe` was not installed). The fallback used Microsoft Word COM to export the DOCX to PDF and the bundled Python `pdf2image` dependency to render page PNGs.

Three render passes were retained locally under `reports/iteration-03/`:

1. `docx-review-final`: first receipt render; all 28 pages were inspected. Page 28 exposed literal `\\n` text inside the receipt code block.
2. `docx-review-final2`: receipt line breaks were repaired to real paragraph line breaks; all 28 pages were inspected and clean.
3. `docx-review-final3`: stale result counts were corrected; all 28 pages were inspected again and clean. Page 28 now shows each ledger line on its own line, with no literal escape sequences.

The final PDF is `reports/iteration-03/docx-review-final3/FGA03_review.pdf`; the PNGs are the page-level visual evidence. The fallback renderer limitation and the corrected receipt are intentionally recorded here rather than hidden as tooling noise.

## Lessons captured for the article

- A passing test ledger is not portable if the harness assumes a browser API that the active Node/jsdom combination no longer supplies.
- The first failed run was useful evidence: the failure was in test setup, not in screen orchestration. The correction therefore stayed in `src/test/setup.ts`.
- Counts in a release receipt must be regenerated from the exact branch and command set; inherited numbers are evidence contamination.
- The screen system remains a presentation coordinator. Backend lifecycle authority and future canonical data work are not retroactively claimed by a navigation refactor.
- A DOCX edit is not complete until the exported pages are inspected. The first receipt render visibly caught a formatting defect that source-level text inspection alone would have missed.
- Databricks access was verified with a read-only query only. FGA-03 has no justification to claim persistence or publication qualification.

## Closure

The implementation correction is isolated to branch `FGA-03`, tagged as `fga03-v1`, and backed by the tests above. The article source was updated locally but was not published. The branch is ready for the next historical-branch review without importing later canonical-persistence work.
