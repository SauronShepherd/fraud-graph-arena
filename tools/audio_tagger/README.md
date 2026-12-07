# FGA audio tagger (development only)

This package is a local, CPU-only authoring tool. It extracts deterministic MP3 descriptors, evaluates declarative memberships, aggregates optional instrument time segments and writes the generated browser assets. It is not imported by the deployed game and must not be added to the web/runtime dependency set.

The checked-in instrument configuration is `not_available`: no model weights are shipped. Instrument estimates require an approved local classifier, a permissive licence, a fixed SHA-256 and time segments. The tagger then unions overlapping intervals and reports a fraction of analysed time in `[0, 1]`. It never derives an instrument percentage from a filename or a heuristic spectral guess.

```powershell
python -m tools.audio_tagger generate
python -m tools.audio_tagger check
```

Signal descriptors are mono, fixed-rate and cached by source SHA-256. Generated outputs, including `song_tags.yaml`, `song_tag_details.json`, `song_graph.json` and the browser projections, are the only files consumed by the game.
