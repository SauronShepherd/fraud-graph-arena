# FGA-16 Panel by Panel implementation log

## Scope

This iteration adds and completes the timed comic layer that was missing from the FGA-15 narrative contract. Every published case package receives a declarative FGA-16 YAML script for its opening and closing scenes. The browser renders one playable panel at a time, keeps the transcript available, optionally speaks English through the browser voice API and loops optional noir music after user activation.

The companion FGA material was reviewed before changing the implementation. The primary comic reference is FGA 15, `C:\Users\angel.alvarez\PycharmProjects\articles\src\content\articles\fga\15-the-world-around-the-case.md`, with the synchronized editorial copy at `C:\ANGEL\Personal\Articles\FGA\FGA_12_20\FGA_15_The_World_Around_the_Case.md`. FGA 16 (`The Radio Knows Your Rhythm`) is the related radio/music article, not the comic source. The existing case scripts and comic assets supplied in `fraud-graph-arena-old/images` were also reviewed. The article is treated as design evidence; the generated YAML and validator are the executable source of truth.

## Decisions

- YAML is authoring truth; the existing FGA-15 JSON narrative manifest remains the compatibility fallback.
- The schema is `fga16-comic-v1` and rejects missing images, empty dialogue, invalid geometry and incomplete voice/typewriter settings.
- Existing quiet case art is copied to stable FGA16 assets for packages without a supplied comic sheet.
- The supplied legacy sheets (`P1`, `P2`, `T1`, `T2`, `T3` and `A1`) are 2x3 editorial pages. The generator uses Pillow to crop each sheet into six deterministic PNG vignettes. P1 has two opening and two closing sheets, so it produces twelve panels per branch; the other supplied cases produce six. The bottom title strip is excluded where present.
- Legacy vignettes carry `embedded_dialogue: true`: their original speech balloons are already part of the authored artwork, so the browser does not draw a second bubble over them. Their authored caption, dialogue and accessible transcript remain in YAML and API responses. This preserves the visual source instead of duplicating text on top of it.
- The generator accepts `--legacy-source-root` (or `FGA_LEGACY_SOURCE_ROOT`) so the supplied composite source directory is explicit and reproducible. It stores one crop per vignette and reuses that image across the three closing outcomes; the branch-specific text remains separate.
- The exact 14 composite source hashes are recorded in `config/narrative/fga16-legacy-sources.sha256`; a clean checkout can reproduce the crops only when that external source root is available. If it is missing, generation fails with an actionable path error instead of silently substituting art.
- Closing scripts keep `EXCELLENT`, `PARTIAL` and `FAILED` variants.
- Every panel records `art_source`, `art_variant` and `art_fallback`. This makes shared environment plates and missing-variant reuse visible instead of presenting them as finished case-specific art.
- Music and SpeechSynthesis are optional and user-triggered. The transcript remains complete when audio or motion is unavailable.
- The repository prefers the YAML timeline whenever a package has one, preventing the legacy registry from returning a composite sheet plus the new panels.

## Coverage

- 14 published case packages.
- 14 YAML scripts.
- 188 referenced panel assets: 104 independent assets for the eight 4+3 package families and 84 independent legacy-vignette assets (including opening/closing source pages, shared across closing variants).
- 120 unique binary image contents after de-duplicating identical approved plates; 188 URL references remain intentionally auditable.
- 272 panel occurrences across all openings and all three closing outcomes.
- Opening timelines and three closing variants for every package.
- `PanelByPanelComic` used by the opening and closing surfaces.

## What, how and why

1. What we generate: one YAML script for each of the 14 published case packages, with an opening sequence and `EXCELLENT`, `PARTIAL` and `FAILED` closing sequences. Each panel has an image URL, timing, transition/effect, caption, explicit alt text, explicit transcript and declarative dialogue.
2. How the source is selected: case-specific supplied sheets are mapped by path/case code (`P1`, `P2`, `T1`, `T2`, `T3`, `A1`). The generator expands every 2x3 page to six positions and crops them without relying on browser sprite coordinates. Run it with the `comic` optional dependency (`Pillow`) and `--legacy-source-root C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena-old\images`. Cases without a supplied sheet use their existing case/environment plate and retain the authored case dialogue. The validator rejects every OPENING/CLOSING PNG that is not referenced by a published package.
3. Why the distinction matters: an independent asset gives the timeline, preload, image failure handling, accessibility and automated coverage one unambiguous unit per vignette. A composite page can look complete while the game has no verifiable panel-by-panel story.
4. Why legacy dialogue is not overlaid: the supplied artwork already contains its designed speech balloons. Overlaying the same lines again would create a visually incorrect double dialogue. The game therefore shows the original balloons in the art and exposes the generated transcript to the narrative layer and accessibility UI.
5. Why closing images are shared: the same supplied closing art is used for each outcome branch, while the result-specific text and sequence remain distinct. This avoids tripling binary assets without collapsing the game logic.

## Verification

| Check | Result |
| --- | --- |
| FGA-16 script validation | 14 packages pass `fga16-comic-v1`; no orphan OPENING/CLOSING PNGs |
| Asset existence and independent-vignette checks | 272 panel occurrences, 188 referenced/shipped PNG assets, 120 unique binary contents |
| Backend narrative regression plus full suite | `3403 passed, 5 skipped` |
| Frontend typecheck and production build | Passed |
| Frontend unit suite | `30` files, `94` tests passed |
| Browser end-to-end suite | `35 passed` against the local server |
| Protected truth boundary | No evaluator truth added to YAML or API |

## Known boundary

The legacy package library contains case-specific quiet art for A1–A3 and P1–P3. The six supplied composite stories now use independent crops. Academy-001, A4 and the three senior scripts use the established shared noir environment plates while retaining independent dialogue, timing and variants. Some case-specific branches also reuse the nearest available approved art: A3 has no COLD set, P2 has only CLEAN art, P3 has no CLEAN art and no dedicated OPEN set, and A3/P3 have fewer source plates than their panel cadence. These are explicit `art_fallback` records and documented release limitations, not hidden substitutions. Replacing them later does not change the comic contract.
