# Deterministic audio labelling

FGA 16 keeps song analysis offline. The browser consumes the checked-in JSON catalogue; it does not decode MP3s to infer a mood while a case is running.

## Requirements

The authoring utility needs Python with `numpy`, `PyYAML` and `imageio-ffmpeg`:

```powershell
python -m pip install numpy PyYAML imageio-ffmpeg
```

The game runtime does not need these packages.

## Label a folder

The wrapper analyses every `*.mp3` file in case-insensitive filename order, writes the YAML source and JSON browser projection, and leaves the input folder untouched:

```powershell
python scripts/label_audio_folder.py `
  --input-dir "C:\path\to\songs" `
  --yaml-output "config/audio/song_profiles.yaml" `
  --json-output "apps/web/public/audio/song_profiles.json"
```

For a game-ready archive, explicitly provide a different output directory. `--replace-output` removes only existing MP3 files in that directory before copying the prepared files:

```powershell
python scripts/label_audio_folder.py `
  --input-dir "C:\path\to\songs" `
  --audio-output-dir "apps/web/public/assets/legacy/audio/archive" `
  --replace-output `
  --expected-count 60 `
  --yaml-output "config/audio/song_profiles.yaml" `
  --json-output "apps/web/public/audio/song_profiles.json"
```

The command refuses an empty folder, a wrong `--expected-count`, or an input/output directory that resolves to the same location. The source filenames and SHA-256 digests remain in the catalogue; the prepared files receive stable numbered noir titles such as `01-the-alibi-that-blinked.mp3`.

## What is measured

The deterministic classifier decodes the first 30 seconds to mono at 11,025 Hz and records duration, approximate tempo, RMS energy, spectral centroid, spectral flux, spectral flatness, dynamic range, onset density and a conservative chroma-template mode estimate. The four radio dimensions are bounded to `[0, 1]`:

- `arousal`: tempo, energy, brightness and spectral change;
- `valence`: a weak mode/brightness/tempo prior;
- `tension`: spectral change, flatness, mode uncertainty and inverse valence;
- `focus`: low onset density, stable dynamics and mode confidence.

Each profile also receives `tempo_band`, `energy_band`, `valence_band`, `tension_band`, `focus_band`, `mode`, `dynamic_band`, `texture_band` and `role`, plus mirrored searchable tags. Energy and texture use robust p10–p90 normalization within the input folder. Bands use `0.33` and `0.67` cut points; tempo uses absolute `slow < 90`, `mid 90–109.99`, `fast >= 110` BPM. This is a deterministic musical description, not a diagnosis of a listener.

The catalogue records `fga16-radio-labeler-v1` and the `fga16-radio-song-profile-v2` schema. If a track is replaced, rerun the utility, review the diff and run the FGA 16 tests before committing the new catalogue.

## Verification

From the repository root:

```powershell
python -m pytest tests/iteration_16_radio/test_adaptive_radio_catalog.py -q
```

The browser-side `AdaptiveRadioModel` consumes the four continuous dimensions, keeps the attributes available for future playlist rules, evaluates the next candidate during playback and advances only after the current track emits `ended`.
