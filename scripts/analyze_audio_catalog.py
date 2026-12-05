"""Build the offline, static music profile used by the adaptive radio.

This is deliberately an offline research/authoring tool.  The browser never decodes
the catalogue to infer a mood at runtime: it consumes the checked-in JSON projection
of the YAML produced here.  The descriptors are musical signal heuristics, not
psychological measurements and not claims about the player.

The optional analysis environment needs numpy and scipy in addition to the project's
runtime dependencies, plus ffmpeg on PATH.  The application itself only consumes the
generated catalogue.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import yaml
from scipy.signal import find_peaks


SAMPLE_RATE = 11_025
ANALYSIS_SECONDS = 30
FRAME = 2_048
HOP = 512


def clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, float(value)))


def robust_scale(value: float, values: list[float]) -> float:
    low, high = np.percentile(np.asarray(values, dtype=float), [10, 90])
    if high - low < 1e-9:
        return 0.5
    return clamp((value - float(low)) / float(high - low))


def title_for(source_file: str) -> str:
    stem = Path(source_file).stem
    stem = re.sub(r"__\d+_$", "", stem)
    stem = re.sub(r"_\d+$", "", stem)
    stem = stem.replace("SONG-", "").replace("_", " ").replace("-", " ")
    return re.sub(r"\s+", " ", stem).strip().title()


def source_id(path: Path) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"legacy_audio_{digest[:20]}"


def decode(path: Path) -> np.ndarray:
    result = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(path),
            "-t",
            str(ANALYSIS_SECONDS),
            "-f",
            "f32le",
            "-ac",
            "1",
            "-ar",
            str(SAMPLE_RATE),
            "pipe:1",
        ],
        check=True,
        stdout=subprocess.PIPE,
    )
    samples = np.frombuffer(result.stdout, dtype=np.float32)
    if samples.size < FRAME:
        raise ValueError(f"audio sample is too short to analyse: {path}")
    return samples


def duration_seconds(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    return max(0.0, float(result.stdout.strip()))


def estimate_mode(spectrum: np.ndarray, frequencies: np.ndarray) -> tuple[str, float]:
    chroma = np.zeros(12, dtype=float)
    valid = frequencies >= 65
    midi = 69 + 12 * np.log2(np.maximum(frequencies[valid], 1e-9) / 440)
    pitch_classes = np.rint(midi).astype(int) % 12
    mean_spectrum = spectrum[:, valid].mean(axis=0)
    for index, pitch_class in enumerate(pitch_classes):
        chroma[pitch_class] += float(mean_spectrum[index])
    if chroma.sum() <= 0:
        return "unknown", 0.0
    chroma /= chroma.sum()
    major = np.asarray([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
    minor = np.asarray([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
    templates: list[tuple[str, np.ndarray]] = []
    for mode, template in (("major", major), ("minor", minor)):
        template = template / template.sum()
        for shift in range(12):
            templates.append((mode, np.roll(template, shift)))
    correlations = [float(np.dot(chroma, template)) for _, template in templates]
    order = np.argsort(correlations)[::-1]
    best = int(order[0])
    margin = max(0.0, correlations[best] - correlations[int(order[1])])
    confidence = clamp(margin * 8)
    return templates[best][0], confidence


def describe(path: Path) -> dict[str, Any]:
    samples = decode(path)
    frame_count = 1 + (len(samples) - FRAME) // HOP
    frames = np.stack([samples[index * HOP : index * HOP + FRAME] for index in range(frame_count)])
    window = np.hanning(FRAME)
    spectrum = np.abs(np.fft.rfft(frames * window, axis=1)) + 1e-9
    frequencies = np.fft.rfftfreq(FRAME, 1 / SAMPLE_RATE)
    rms = np.sqrt(np.mean(frames**2, axis=1))
    centroid = (spectrum * frequencies).sum(axis=1) / spectrum.sum(axis=1)
    log_spectrum = np.log(spectrum)
    flux = np.maximum(0, np.diff(log_spectrum, axis=0)).mean(axis=1)
    flatness = np.exp(log_spectrum.mean(axis=1)) / spectrum.mean(axis=1)
    envelope = rms / (np.median(rms) + 1e-9)
    onset = np.maximum(0, np.diff(envelope, prepend=envelope[0])) + np.pad(flux, (1, 0))
    min_distance = max(1, int(SAMPLE_RATE * 60 / (180 * HOP)))
    peaks, _ = find_peaks(onset, distance=min_distance, prominence=max(0.01, float(np.percentile(onset, 70) * 0.08)))
    intervals = np.diff(peaks)
    tempo = 0.0
    if len(intervals) >= 2:
        tempo = 60 * SAMPLE_RATE / (float(np.median(intervals)) * HOP)
        while tempo < 65:
            tempo *= 2
        while tempo > 175:
            tempo /= 2
    mode, mode_confidence = estimate_mode(spectrum, frequencies)
    return {
        "duration_s": round(duration_seconds(path), 3),
        "tempo_bpm": round(tempo or 90.0, 2),
        "rms_db": round(20 * math.log10(max(float(np.median(rms)), 1e-6)), 2),
        "centroid_hz": round(float(np.median(centroid)), 2),
        "spectral_flux": round(float(np.median(flux)), 5),
        "spectral_flatness": round(float(np.median(flatness)), 5),
        "dynamic_range": round(float(np.percentile(rms, 90) - np.percentile(rms, 10)), 5),
        "onsets_per_min": round(len(peaks) / max(len(samples) / SAMPLE_RATE, 1e-9) * 60, 2),
        "mode": mode,
        "mode_confidence": round(mode_confidence, 3),
    }


def build_catalog(audio_dir: Path) -> list[dict[str, Any]]:
    files = sorted(audio_dir.glob("*.mp3"), key=lambda item: item.name.lower())
    if len(files) != 60:
        raise ValueError(f"expected the 60 canonical archive tracks, found {len(files)}")
    raw = [(path, source_id(path), describe(path)) for path in files]
    tempo = [item[2]["tempo_bpm"] for item in raw]
    rms = [item[2]["rms_db"] for item in raw]
    centroid = [item[2]["centroid_hz"] for item in raw]
    flux = [item[2]["spectral_flux"] for item in raw]
    flatness = [item[2]["spectral_flatness"] for item in raw]
    onsets = [item[2]["onsets_per_min"] for item in raw]
    dynamics = [item[2]["dynamic_range"] for item in raw]
    catalog: list[dict[str, Any]] = []
    for path, track_id, descriptor in raw:
        tempo_norm = robust_scale(descriptor["tempo_bpm"], tempo)
        energy_norm = robust_scale(descriptor["rms_db"], rms)
        brightness_norm = robust_scale(descriptor["centroid_hz"], centroid)
        flux_norm = robust_scale(descriptor["spectral_flux"], flux)
        flatness_norm = robust_scale(descriptor["spectral_flatness"], flatness)
        onset_norm = robust_scale(descriptor["onsets_per_min"], onsets)
        dynamics_norm = robust_scale(descriptor["dynamic_range"], dynamics)
        arousal = clamp(0.35 * tempo_norm + 0.3 * energy_norm + 0.2 * brightness_norm + 0.15 * flux_norm)
        mode_prior = {"major": 0.66, "minor": 0.37, "unknown": 0.5}[descriptor["mode"]]
        valence = clamp(mode_prior + 0.1 * (brightness_norm - 0.5) + 0.08 * (tempo_norm - 0.5))
        tension = clamp(0.35 * flux_norm + 0.25 * flatness_norm + 0.2 * (1 - descriptor["mode_confidence"]) + 0.2 * (1 - valence))
        focus = clamp(0.45 * (1 - onset_norm) + 0.3 * (1 - dynamics_norm) + 0.25 * descriptor["mode_confidence"])
        tags = ["legacy-radio"]
        if path.name.upper().startswith("SONG-"):
            tags.append("case-soundtrack")
        if "PRESENTATION" in path.name.upper() or "INITIAL" in path.name.upper():
            tags.append("opening")
        if "CONCLUSION" in path.name.upper():
            tags.append("closing")
        if arousal >= 0.67:
            tags.append("high-energy")
        elif arousal <= 0.33:
            tags.append("low-energy")
        if valence >= 0.62:
            tags.append("bright")
        elif valence <= 0.38:
            tags.append("dark")
        if tension >= 0.62:
            tags.append("tense")
        else:
            tags.append("steady")
        catalog.append(
            {
                "id": track_id,
                "title": title_for(path.name),
                "source_file": path.name,
                "path": f"/assets/legacy/audio/archive/{path.name}",
                "duration_s": descriptor["duration_s"],
                "tempo_bpm": descriptor["tempo_bpm"],
                "features": {
                    "arousal": round(arousal, 3),
                    "valence": round(valence, 3),
                    "tension": round(tension, 3),
                    "focus": round(focus, 3),
                },
                "tags": tags,
                "descriptors": descriptor,
                "analysis_confidence": round(clamp(0.45 + 0.45 * descriptor["mode_confidence"]), 3),
            }
        )
    return catalog


def write_outputs(catalog: list[dict[str, Any]], yaml_path: Path, json_path: Path) -> None:
    document = {
        "schema_version": "fga16-radio-song-profile-v1",
        "analysis": {
            "method": "offline signal descriptors from the first 30 seconds; tempo, RMS, spectral centroid, flux, flatness, onset density and conservative chroma mode estimate",
            "source_count": len(catalog),
            "semantic_warning": "arousal, valence, tension and focus describe musical material; they are not diagnoses or measurements of a player",
        },
        "songs": catalog,
    }
    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    yaml_path.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")
    json_path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audio-dir", type=Path, default=Path("apps/web/public/assets/legacy/audio/archive"))
    parser.add_argument("--yaml-output", type=Path, default=Path("config/audio/song_profiles.yaml"))
    parser.add_argument("--json-output", type=Path, default=Path("apps/web/public/audio/song_profiles.json"))
    args = parser.parse_args()
    catalog = build_catalog(args.audio_dir)
    write_outputs(catalog, args.yaml_output, args.json_output)
    print(f"wrote {len(catalog)} static song profiles to {args.yaml_output} and {args.json_output}")


if __name__ == "__main__":
    main()
