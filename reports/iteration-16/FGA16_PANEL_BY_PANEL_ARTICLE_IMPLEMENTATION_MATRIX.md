# FGA-16 Panel by Panel article matrix

| Article claim | Implementation evidence | Verification |
| --- | --- | --- |
| One YAML script per case | `case-packages/*/narrative/comic.yaml` | `tests/iteration_16/test_comic_scripts.py` |
| Bubble timing, geometry and origin are declarative | `contracts/narrative/fga16-comic.schema.json` | Schema validation across 14 packages |
| Supplied legacy sheets become independent playable vignettes | `scripts/generate_fga16_comics.py --legacy-source-root ...` | Inventory expects 6/12 panels and two-index PNG names |
| Legacy sheets do not duplicate live bubbles | `embedded_dialogue` in YAML and `PanelByPanelComic.tsx` | Frontend transcript and embedded-dialogue tests |
| Opening and closure both use the player | `PanelByPanelComic.tsx`, opening and resolution pages | Frontend typecheck and frontend unit suite |
| Voice and music remain optional | YAML `voice`/`music`, user-triggered `<audio>` and SpeechSynthesis | Transcript-first UI and existing audio tests |
| Asset count is reproducible | `scripts/generate_fga16_comics.py`, `config/narrative/fga16-legacy-sources.sha256` and `scripts/validate_fga16_comics.py` | 272 occurrences, 188 referenced/shipped assets, 120 unique binary contents, 0 orphans |
| Panel text is accessible and auditable | YAML `alt_text` and `transcript`, API projection | Schema requires both fields |
| Legacy art is not generic inventory theatre | Explicit per-vignette scripts in `generate_fga16_comics.py` | No repeated legacy template text; transcripts unique within each sequence |
| Branch art limitations are visible | YAML `art_source`, `art_variant`, `art_fallback` | Shared plates and missing COLD/CLEAN/OPEN variants are reported rather than hidden |

## Source boundary

The comic article is FGA 15, `15-the-world-around-the-case.md`. FGA 16, `16-panel-by-panel.md`, remains the radio/music article and is intentionally not used as the comic specification. The 14 supplied composite sheets are external inputs under `fraud-graph-arena-old/images`; their SHA-256 manifest is committed so a regeneration can verify that the same originals were used.
