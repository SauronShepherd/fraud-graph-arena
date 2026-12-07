# FGA-16 adaptive radio implementation log

## Scope

- Article: new `FGA Radio: A Radio Under Pressure` at `fga/25-radio-under-pressure.md`.
- The original `FGA 16: Panel by Panel` article remains at `fga/16-panel-by-panel.md`; no existing article was renumbered.
- The game changes are being applied on the user's existing `main` checkout. Parallel comic work is preserved and is outside this focused radio commit.
- The radio article is a direct route in the articles project; no article image or audio bytes were regenerated.

No temporary worktree is created for this follow-up.

## Delivered surfaces

1. `scripts/analyze_audio_catalog.py` performs deterministic offline signal analysis of every MP3 in a folder and writes the checked-in YAML source plus browser JSON projection.
2. `scripts/label_audio_folder.py` is the documented authoring utility: it labels a folder, copies stable noir-named prepared files when requested and never modifies the input folder.
3. `config/audio/song_profiles.yaml` stores the static song study. It records duration, approximate tempo, signal descriptors, four bounded musical features, nine categorical attributes, mirrored tags, SHA-256 provenance and analysis confidence. It explicitly states that those values describe recordings, not players.
4. `apps/web/public/audio/song_profiles.json` is the browser-safe projection of the YAML catalogue.
5. `apps/web/src/narrative/adaptiveRadio.ts` implements v2 catalogue validation, objective pressure mapping, deterministic ranking, ten-minute revisit cooldown and the complete-track handoff contract.
6. `AdaptiveRadioPlayer` delegates volume, mute, reduced-sensory and fallback policy to `AudioManager`; it requests the next track only from the active element's `ended` callback.
7. `apps/web/src/narrative/adaptiveRadio.test.ts` covers careful successful, accelerated error-prone and mixed/recency behaviours, out-of-order telemetry, no mid-track replacement and ended-only advancement.
8. `tests/iteration_16_radio/test_adaptive_radio_catalog.py` validates YAML/JSON parity, 60-track coverage, unique IDs, prepared filenames, attributes, tags, existing files and bounded features.
9. `config/narrative/legacy-media.v2.json` now points its 60-entry legacy registry at the prepared filenames, preserving source names, bytes and SHA-256 receipts.
10. `docs/audio/label-audio-folder.md` documents the authoring environment, deterministic rules, output contract and verification command.
11. The article project contains the new direct route and restores the original FGA 16 comic article without renumbering.
12. The generated radio lab is available from the article and game public trees; no new image regeneration was needed for the catalogue refresh.

## Scientific boundary

The implementation is an interpretable pressure-selection policy, not a trained personality classifier. Its inputs are musical descriptors, the graph and objective case pressure. A station change is a plain request for another selection and creates no player signal. The offline labeler is deterministic feature engineering with a versioned v2 schema; the article cites the tempo/emotion, musical-structure and physiological-response literature while preserving the mixed or preliminary status of the evidence.

## Qualification commands

| Check | Result |
| --- | --- |
| `python scripts/label_audio_folder.py ... --replace-output --expected-count 60` | 60 profiles generated; 60 prepared copies; every source/output SHA-256 matched |
| `python -m tools.audio_tagger.cli check` | 60 songs; 240 graph edges; deterministic outputs current |
| `pytest tests/iteration_16_radio -q` | 11 passed |
| `pytest tests/iteration_16_radio tests/iteration_20/test_legacy_media.py -q` | 17 passed |
| `npm test -- --run src/narrative/adaptiveRadio.test.ts` | 9 passed |
| `npm test -- --run` in `apps/web` | 30 files; 97 tests passed |
| `npm run typecheck` in `apps/web` | Passed |
| `npm run build` in `apps/web` | Production bundle built successfully |
| `npm run test:e2e -- audio-radio-lab.spec.ts` | 1 passed |
| Article `npm run content:validate` | 136 canonical articles validated |
| Article `npm run build` | 289 pages built; FGA 16 and FGA 25 routes emitted; Pagefind indexed 299 pages and 18,277 words |

The focused and full suites were rerun after the relocation. The article and asset builds intentionally retain their existing dependency-install warnings in the handoff rather than silently changing dependency policy.
