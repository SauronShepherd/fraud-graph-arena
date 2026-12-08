# FGA audio tagger (development only)

This package is a local, CPU-only authoring tool. It extracts deterministic MP3 descriptors, evaluates declarative memberships, aggregates optional instrument time segments and writes the generated browser assets. It is not imported by the deployed game and must not be added to the web/runtime dependency set.

The default instrument model is the pinned YAMNet ONNX export (`--instrument-model yamnet`). On first use, the tagger downloads the model and class map to the user cache, verifies both SHA-256 values, and never writes model weights to Git, the web bundle or Databricks. The checked-in run uses the tested `0.25` confidence threshold: it improves coverage for sparse classes while retaining confidence-filtered segments. Use `--instrument-model none` to reproduce a no-model run. Instrument estimates are time segments from AudioSet classes; the tagger unions overlapping intervals and reports a fraction of analysed time in `[0, 1]`. It never derives an instrument percentage from a filename or a heuristic spectral guess.

```powershell
python -m tools.audio_tagger generate --instrument-model yamnet
python -m tools.audio_tagger check
```

Signal descriptors are mono, fixed-rate and cached by source SHA-256. Generated outputs, including `song_catalog`, `song_profiles`, `song_tags`, `song_tag_details`, `song_graph` and the browser projections, are checked together by `check`; stale tempo targets or mismatched YAML/JSON projections fail the command.

The generated graph contains the menu song, radio gameplay songs and the two
canonical narrative cues, with four outgoing nearest-neighbour edges per node.
The runtime gives the narrative cues a lower non-zero role weight so they can
recur during play without dominating the initial rotation.
