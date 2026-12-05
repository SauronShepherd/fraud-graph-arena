# FGA-16 adaptive radio implementation log

## Scope

- Article: `FGA 16: The Radio Knows Your Rhythm`.
- Game branch: `FGA-16`, created from the clean `FGA-20` HEAD `c31c3ad` in a dedicated worktree.
- Article branch: `FGA-16`, final commit `127c5ca5f2678723111e069cee08f5c4024edc59`, created from the clean article `main` HEAD `36d2d79` in a dedicated worktree.
- Assets branch: `FGA-16`, final commit `3a44445b8edc76c3e33519552bd3044e8de62a99`, created from the clean assets `main` HEAD `7d5031b` in a dedicated worktree.
- Editorial placement: the radio article now sits between FGA 15's narrative/audio foundation and FGA 17's testing article; FGA 16–21 were renumbered to FGA 17–22.

The original dirty game worktree (now on branch `FGA-21`), article-main and assets-main worktrees were not modified.

## Delivered surfaces

1. `scripts/analyze_audio_catalog.py` performs offline signal analysis of the 60 canonical MP3 files and writes the checked-in YAML source plus browser JSON projection.
2. `config/audio/song_profiles.yaml` stores the static song study. It records duration, approximate tempo, signal descriptors, four bounded musical features and analysis confidence. It explicitly states that those values describe recordings, not players.
3. `apps/web/public/audio/song_profiles.json` is the browser-safe projection of the YAML catalogue.
4. `apps/web/src/narrative/adaptiveRadio.ts` implements catalogue validation, smoothed player-state estimation, deterministic ranking, ten-minute revisit cooldown and the complete-track handoff contract.
5. `AdaptiveRadioPlayer` delegates volume, mute, reduced-sensory and fallback policy to `AudioManager`; it requests the next track only from the active element's `ended` callback.
6. `apps/web/src/narrative/adaptiveRadio.test.ts` covers careful successful, accelerated error-prone and mixed/recency behaviours, out-of-order telemetry, no mid-track replacement and ended-only advancement.
7. `tests/iteration_16_radio/test_adaptive_radio_catalog.py` validates YAML/JSON parity, 60-track coverage, unique IDs, existing files and bounded features.
8. The article worktree contains the direct route and adds only `fga--16-the-radio-knows-your-rhythm` to the unlisted set.
9. The assets worktree contains the two generated series images under `images/articles/fga/16-the-radio-knows-your-rhythm/`.

## Scientific boundary

The implementation is an interpretable adaptive-selection model, not a trained personality classifier. Its priors are musical descriptors and bounded play-state signals. The article cites the tempo/emotion, musical-structure, music/cognition, music/personality and player-modelling literature while preserving the mixed or preliminary status of the evidence.

## Qualification commands

| Check | Result |
| --- | --- |
| `python scripts/analyze_audio_catalog.py` | 60 YAML/JSON profiles generated |
| `pytest tests/iteration_16_radio -q` | 2 passed |
| `npm test -- --run src/narrative/adaptiveRadio.test.ts` | 6 passed |
| `npm test -- --run` in `apps/web` | 28 files; 82 tests passed |
| `npm run typecheck` in `apps/web` | Passed |
| Article `npm run content:validate` | 133 canonical articles validated |
| Article `npm run check:links` | 130 same-origin URLs, no failures |
| Article `npm run build` | 285 pages built; FGA 16–22 routes emitted; Pagefind indexed 294 pages and 19,781 words |

The focused and full suites were rerun after the relocation. The article and asset builds intentionally retain their existing dependency-install warnings in the handoff rather than silently changing dependency policy.
