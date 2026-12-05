# FGA-16 article / implementation / evidence matrix

| Article promise | Implementation | Evidence | Status |
| --- | --- | --- | --- |
| The 60 canonical tracks receive a static offline study | `scripts/analyze_audio_catalog.py`; `config/audio/song_profiles.yaml`; browser JSON projection | `test_static_catalog_has_one_profile_for_each_canonical_track` | PASS |
| Every song gets deterministic tags and categorical attributes | `fga16-radio-labeler-v1`; v2 `attributes`, mirrored tags, SHA-256 provenance and stable noir filenames | catalog schema test; source/output SHA-256 parity check | PASS |
| Any MP3 folder can be labelled and prepared without mutating its source | `scripts/label_audio_folder.py`; `docs/audio/label-audio-folder.md` | 60-file preparation run; all 60 output hashes match the source folder | PASS |
| Existing legacy media references remain valid after renaming | `config/narrative/legacy-media.v2.json` archive paths updated to `prepared_file` values | legacy media regression and 60-entry path/size check | PASS |
| Musical material is described on arousal, valence, tension and focus axes | YAML `features`; `MusicVector`; weighted `featureDistance` | YAML/JSON bounds test; adaptive-radio unit tests | PASS |
| Player movement and decisions update a recent play-state estimate | `PlayerMove`; `AdaptiveRadioModel.observe`; exponential moving average | careful and accelerated player tests | PASS |
| Correct and erroneous decisions matter without becoming a diagnosis | bounded correctness/risk/reversal contributions; no personality labels | article research section; model API exposes `PlayerSnapshot` only | PASS |
| The next track is prepared while the current track plays | `planNext` caches a preview and may be refreshed by telemetry | no-mid-track replacement test | PASS |
| A current track always finishes before the next one starts | `AdaptiveRadioPlayer` advances from `ended`; `finishTrack` is the only handoff | ended-callback test | PASS |
| Previously played tracks return only after a prudent interval when possible | ten-minute `revisitAfterMs` cooldown with safe relaxation if needed | recency/cooldown test | PASS |
| Existing audio preferences and fallbacks remain authoritative | `AudioPlayOptions`; `AudioManager` owns playback policy | typecheck plus inherited audio tests | PASS |
| The article is available with the definitive series numbering | FGA 16 file and one unlisted slug | final content validation and static build | PASS |
| The two article images match the FGA visual language | assets branch `FGA-16`, final renumbering commit | generated and visually inspected cover and infographic | PASS |

The matrix does not claim that adaptive music improves player performance or that gameplay telemetry can recover stable personality traits. Those remain future human-study questions.
