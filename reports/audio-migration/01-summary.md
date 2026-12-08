# Audio migration and radio summary

## Result

- 65 MP3s are served directly from `apps/web/public/assets/audio/`:
  60 canonical radio tracks (`00..59`) and five numbered compatibility files.
- The first track is `00-the-alibi-that-blinked.mp3`, the only menu cue and the
  fixed music for path and case selection screens.
- `case_open` and `case_close` roles are used by opening and closing comics;
  the generated role tests require slow/sad and slow/joyful memberships.
- `60-navigation-theme.mp3` remains catalogued as `other` and is excluded
  from radio selection.
- Tracks `60..64` are byte-preserving compatibility aliases. They
  are not the active opening/closing cues; the comic player uses canonical
  tracks 05 and 35, whose generated role memberships satisfy the slow/sad and
  slow/joyful contracts.
- The SHA-256 migration manifest is `reports/audio-migration/00-audio-manifest.json`.

## Catalogue and tagging

`config/audio/song_catalog.yaml` is the canonical 60-song catalogue. Generated
outputs are `song_tags.yaml/json`, `song_graph.json`, `song_tag_details.json`
and the compatibility `song_profiles.yaml/json`. Tags are deterministic numeric
memberships, not literal listener labels. The graph has 60 nodes (gameplay,
menu `00` and the two canonical narrative cues) and four directed
nearest-neighbour edges per node. The menu and narrative roles have lower
non-zero initial gameplay weights; they are not silently excluded.

Instrument detection uses the pinned YAMNet ONNX model. The utility downloads
the model and class map to the user cache on demand, verifies SHA-256, and
never places weights in Git, the web bundle or Databricks. The checked-in
segments and numeric memberships are derived from confidence-qualified
AudioSet instrument windows; overlapping windows are unioned. The graph uses
music weight `0.7` and instrument weight `0.3`. Tagger dependencies, cache and
weights are development-only and are not part of the web bundle.

## Runtime policy

Pressure is `max(1 - coins_left/coins_start, 1 - time_left/time_start)` with
safe bounds. The configured pressure curve maps it to tempo, energy and
tension. The shared selector uses graph neighbours, target fit, graph
affinity, novelty/cooldown, role weight and exploration, then seeded softmax.
Explanations expose every factor, contribution, neighbour and the complete
candidate distribution. The current track stays active until `ended`; a manual
station advance queues the next selection without learning from the request.
No server/local radio persistence or bandit is used.

## Reproduction

```text
python scripts/audio/build_song_catalog.py
python -m tools.audio_tagger generate --instrument-model yamnet
python scripts/audio/build_profile_projection.py
python -m tools.audio_tagger check
python tools/audio_tagger/render_lab.py
```

The offline demo is `/interactive/fga-radio-lab.html`; it has Radio and
Tagging tabs, graph visualisation, three test modes per tab and the same
selector core as the runtime.

## Verification run

- `python -m tools.audio_tagger check`: 60 songs, 240 graph edges.
- `pytest tests/iteration_16_radio -q`: 11 passed.
- `pytest tests/iteration_20/test_legacy_media.py -q`: 6 passed.
- `npm test -- --run src/narrative/adaptiveRadio.test.ts`: 8 passed.
- `npm run typecheck`, `npm run build`: passed.
- `npm run test:e2e -- audio-radio-lab.spec.ts`: 1 passed; graph, controls,
  Tagging tab and browser-error guard exercised.

## Limitations

The musical descriptors and AudioSet instrument scores are weak, interpretable
proxies, not facts about a player. Instrument percentages depend on the pinned
detector and its confidence threshold. The policy is deliberately small and hand-declared;
future work may compare it with richer models only if the added complexity is
useful for the game and the talk.

## Final review passes

The integrated result was reviewed in ten passes with the same model context:

1. physical audio layout and byte-preserving renames;
2. canonical catalogue, paths, IDs and compatibility projection;
3. menu/open/close/gameplay/other role routing and emotional contracts;
4. bounded numeric tags and honest instrument-detector status;
5. deterministic k-NN graph size, vectors and edge count;
6. pressure, factor weights and positive probabilities without a station-change preference;
7. AudioManager ownership, queued station changes and `ended`-only activation;
8. backend/frontend pressure wiring, typecheck and build;
9. offline lab/article parity, accessibility controls and browser checks;
10. whitespace, active archive references, commit scope, remote `main` and worktree inventory.

No temporary worktree was created. Pre-existing unrelated worktree/index changes
were left untouched.
