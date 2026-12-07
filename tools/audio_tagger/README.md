# FGA audio tagger (development only)

This package is a local, CPU-only authoring tool. It extracts deterministic MP3 descriptors, evaluates declarative memberships, aggregates optional instrument time segments and writes the generated browser assets. It is not imported by the deployed game and must not be added to the web/runtime dependency set.

The checked-in instrument configuration is `not_available`: no model weights are shipped. Generated instrument memberships and time percentages are `null`, not zero. The graph consequently uses music/instrument weights `1.0/0.0` until an approved detector is available. Instrument estimates require an approved local classifier, a permissive licence, a fixed SHA-256 and time segments. When available, the tagger unions overlapping intervals and reports a fraction of analysed time in `[0, 1]`. It never derives an instrument percentage from a filename or a heuristic spectral guess.

```powershell
python -m tools.audio_tagger generate
python -m tools.audio_tagger check
```

Signal descriptors are mono, fixed-rate and cached by source SHA-256. Generated outputs, including `song_tags.yaml`, `song_tag_details.json`, `song_graph.json` and the browser projections, are the only files consumed by the game.

The generated graph contains the menu song, radio gameplay songs and the two
canonical narrative cues, with four outgoing nearest-neighbour edges per node.
The runtime gives the narrative cues a lower non-zero role weight so they can
recur during play without dominating the initial rotation.
