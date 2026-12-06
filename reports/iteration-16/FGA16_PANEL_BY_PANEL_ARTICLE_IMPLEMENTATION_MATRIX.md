# FGA-16 Panel by Panel article matrix

| Article claim | Implementation evidence | Verification |
| --- | --- | --- |
| One YAML script per case | `case-packages/*/narrative/comic.yaml` | `tests/iteration_16/test_comic_scripts.py` |
| Bubble timing, geometry and origin are declarative | `contracts/narrative/fga16-comic.schema.json` | Schema validation across 14 packages |
| Legacy sheets do not duplicate live bubbles | `narrative/adapters/memory.py` scripted projection | Repository timeline assertions |
| Opening and closure both use the player | `PanelByPanelComic.tsx`, opening and resolution pages | Frontend typecheck and 76 tests |
| Voice and music remain optional | YAML `voice`/`music`, user-triggered `<audio>` and SpeechSynthesis | Transcript-first UI and existing audio tests |
| Asset count is reproducible | `scripts/generate_fga16_comics.py` | 181 shipped files |
