# Audio catalogue and deterministic tagging

FGA keeps the 65 project-owned/licensed MP3s flat in
`apps/web/public/assets/audio/`: numbered files `00..64`, with the
numbered compatibility files `60-navigation-theme.mp3`, `61-case-open-p1.mp3`,
`62-case-close-p1.mp3`, `63-case-open-p2.mp3` and `64-case-close-p2.mp3`. There is no
audio subfolder.

## Source of truth

`config/audio/song_catalog.yaml` is the canonical 60-song catalogue. Every
record has a stable `id`, title, slug, served file, duration, SHA-256,
original source filename and a role: `menu`, `case_open`, `case_close`,
`radio_gameplay` or `other`. Runtime logic uses the ID and role, never a
filename. `apps/web/public/audio/song_catalog.json` is its browser projection;
`song_profiles.yaml/json` is generated compatibility output.

The migration and projection commands are deterministic:

```powershell
python scripts/audio/migrate_audio_layout.py --dry-run

# Apply the reviewed plan explicitly:
python scripts/audio/migrate_audio_layout.py --apply
python scripts/audio/build_song_catalog.py
python -m tools.audio_tagger generate
python scripts/audio/build_profile_projection.py
python -m tools.audio_tagger check
```

The migration manifest records the SHA-256 receipt. The first radio song is
`00-the-alibi-that-blinked.mp3`; it is the only menu song and is used on path
and case selection screens. Opening and closing comics use the `case_open` and
`case_close` role tracks. The old navigation theme is retained only as an
explicit `60-navigation-theme.mp3` fallback asset and is not part of radio
selection. Tracks `60..64` are compatibility aliases from the old
narrative registry, not five additional role cues: the active comic player
resolves opening and closing music to the canonical 05 and 35 tracks. Their
bytes are preserved because the migration is rename-only; the emotional role
contract is tested against the tracks that the game actually plays.

## Tags, rules and instruments

The local CPU-only tagger reads `config/audio/tagging_rules.yaml` and emits:

- `config/audio/song_tags.yaml` and `apps/web/public/audio/song_tags.json`;
- `apps/web/public/audio/song_graph.json`, a deterministic k-NN graph;
- `apps/web/public/audio/song_tag_details.json`, including instrument timelines;
- `config/audio/.descriptor-cache.json`, which is development-only.

Emotional and tempo tags are numeric memberships in `[0, 1]`, not literal
labels. Rules are declarative and can be tested for monotonic ramps. Audio
descriptors are calculated offline once; the browser never analyses MP3s.

Instrument memberships are percentages of analysed time after unioning
overlapping, confidence-qualified time segments. The local authoring utility
uses a pinned YAMNet ONNX detector and downloads its model and class map to the
user cache on demand. Both files are SHA-256 verified and remain outside Git,
the game bundle and Databricks. The checked-in output contains only derived
segments, provenance and numeric memberships. Running with
`--instrument-model none` remains supported and restores the explicit
`null`/unknown state; missing evidence is never treated as evidence of
absence.

## Runtime radio and lab

Pressure depends only on objective case state:

```text
max(1 - coins_left / coins_start,
    1 - time_left / time_start)
```

It is clamped to `[0, 1]` and mapped through the configured tempo/energy/
tension curve. At track end, the shared selector ranks graph neighbours by
target fit, graph affinity, novelty/cooldown, role weight and exploration,
then samples a seeded softmax distribution. A station change is only a manual
request for another selection; it does not update a player profile or change
future probabilities. The current track is not replaced mid-play.
The graph includes the menu track and the two canonical narrative cues; their
role weights are low but non-zero (`0.18` for menu and `0.08` for each
open/close cue versus `1.0` for normal gameplay), so those songs can recur
without dominating the initial rotation.

The generated offline demo is
`/interactive/fga-radio-lab.html`. It has Radio and Tagging tabs, graph
visualisation, three test modes per tab, what-if rule controls, real audio
previews and the same selector core used by the game. It does not load
development tools or model weights. Open it through the Vite app or inspect the
generated standalone HTML offline.

Run the focused checks with:

```powershell
python -m pytest tests/iteration_16_radio -q
cd apps/web
npm run typecheck
npm test -- --run src/narrative/adaptiveRadio.test.ts
```
