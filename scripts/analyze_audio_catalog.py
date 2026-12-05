"""Build the deterministic, offline music profile used by the adaptive radio.

The browser never decodes the catalogue or infers a mood at runtime.  This authoring
tool decodes a fixed first window of every MP3, extracts reproducible signal
descriptors, maps them to four bounded radio dimensions, and emits YAML plus the
browser JSON projection.  The dimensions describe musical material; they are not
psychological diagnoses and do not claim to measure a player's personality.

The optional analysis environment needs numpy, PyYAML and imageio-ffmpeg.  The
application itself only consumes the generated catalogue.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np
import yaml


SAMPLE_RATE = 11_025
ANALYSIS_SECONDS = 30
FRAME = 2_048
HOP = 512
CLASSIFIER_VERSION = "fga16-radio-labeler-v1"
PATH_PREFIX = "/assets/legacy/audio/archive"

# A fixed bank makes the prepared filenames and titles stable across machines.
# The source filename remains in each profile for provenance.
NOIR_TITLES = [
    "The Alibi That Blinked",
    "Murder by Small Talk",
    "The Corpse Had Receipts",
    "A Very Suspicious Umbrella",
    "Dead Men Tell Bad Jokes",
    "The Witness Wore Plaid",
    "Rain Checks the Crime Scene",
    "The Knife Takes Notes",
    "No Body, No Problem",
    "Evidence with a Pulse",
    "The Alibi Needs Coffee",
    "Guilty Until Further Snacks",
    "The Shadow Owes Rent",
    "A Body in the Bookkeeping",
    "The Corpse Missed Its Deadline",
    "Clues in a Cheap Suit",
    "The Detective's Last Biscuit",
    "Motive Pending, Coffee Hot",
    "The Suspect Has Left the Building",
    "A Dark Alley and a Worse Plan",
    "The Fingerprint Has an Alibi",
    "Case Closed, Wallet Open",
    "The Victim Hated Jazz",
    "Nobody Asked the Knife",
    "The Rain Knows Too Much",
    "Witness Protection, Budget Edition",
    "The Corpse Was a Little Late",
    "An Envelope Full of Trouble",
    "The Missing Link Went Missing",
    "The Gumshoe Has Shoe Problems",
    "A Briefcase of Bad Decisions",
    "The Bloodstain Needs Editing",
    "The Culprit Was Overbooked",
    "Dead End with Customer Service",
    "The Alibi Came in Paperback",
    "A Motive in Three Easy Payments",
    "The Detective Charges by Clue",
    "The Body Had a Backup Plan",
    "A Hunch in a Trench Coat",
    "The Case of the Nervous Lamp",
    "A Suspicion with Benefits",
    "The Crime Scene Needs Mopping",
    "The Informant Wants a Receipt",
    "The Suspect Is Technically Soup",
    "A Clue with Poor Timing",
    "The Night Shift Found a Body",
    "The Evidence Is Feeling Moody",
    "The Murder Was Poorly Proofread",
    "The Cold Case Has a Fever",
    "The Last Witness Forgot Why",
    "The Detective's Expenses Are Alive",
    "A Corpse with Excellent Manners",
    "The Motive Fell Downstairs",
    "The Alibi Is on Hold",
    "A Knife, a Note, and No Refund",
    "The Shadow Has a Union",
    "The Case Refuses to Behave",
    "A Dead Quiet Panic",
    "The Culprit Hired an Accountant",
    "The Final Clue Has Parking",
]


def clamp(value: float, lower: float = 0.0, upper: float = 1.0) -> float:
    return max(lower, min(upper, float(value)))


def robust_scale(value: float, values: list[float]) -> float:
    low, high = np.percentile(np.asarray(values, dtype=float), [10, 90])
    if high - low < 1e-9:
        return 0.5
    return clamp((value - float(low)) / float(high - low))


def _ffmpeg() -> str:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as error:
        raise RuntimeError(
            "audio analysis needs imageio-ffmpeg; install it with "
            "python -m pip install imageio-ffmpeg"
        ) from error


def _slug(value: str) -> str:
    ascii_value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", ascii_value.lower())).strip("-")


def title_for_index(index: int, source_file: str) -> str:
    if index < len(NOIR_TITLES):
        return NOIR_TITLES[index]
    stem = Path(source_file).stem.replace("_", " ").replace("-", " ")
    return f"Case File {index + 1}: {re.sub(r'\s+', ' ', stem).strip().title()}"


def source_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_id(digest: str, occurrence: int = 0) -> str:
    suffix = f"_{occurrence + 1}" if occurrence else ""
    return f"legacy_audio_{digest[:20]}{suffix}"


def decode(path: Path) -> np.ndarray:
    result = subprocess.run(
        [
            _ffmpeg(),
            "-v",
            "error",
            "-nostdin",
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
        [_ffmpeg(), "-hide_banner", "-nostdin", "-i", str(path), "-f", "null", "-"],
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", result.stderr)
    if not match:
        raise ValueError(f"could not read duration from audio file: {path}")
    hours, minutes, seconds = match.groups()
    return max(0.0, int(hours) * 3600 + int(minutes) * 60 + float(seconds))


def deterministic_peaks(values: np.ndarray, distance: int, threshold: float) -> np.ndarray:
    """Small scipy-free peak detector with explicit deterministic tie breaking."""

    if len(values) < 3:
        return np.asarray([], dtype=int)
    candidates = [
        index
        for index in range(1, len(values) - 1)
        if values[index] >= threshold
        and values[index] >= values[index - 1]
        and values[index] > values[index + 1]
    ]
    selected: list[int] = []
    for index in sorted(candidates, key=lambda item: (-float(values[item]), item)):
        if all(abs(index - previous) >= distance for previous in selected):
            selected.append(index)
    return np.asarray(sorted(selected), dtype=int)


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
    peaks = deterministic_peaks(
        onset,
        distance=min_distance,
        threshold=max(0.01, float(np.percentile(onset, 70) * 0.08)),
    )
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
        "analysis_window_s": min(ANALYSIS_SECONDS, round(len(samples) / SAMPLE_RATE, 3)),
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


def _band(value: float, low: str, middle: str, high: str) -> str:
    if value <= 0.33:
        return low
    if value >= 0.67:
        return high
    return middle


def classify(
    descriptor: dict[str, Any], source_file: str, normalized: dict[str, float]
) -> tuple[dict[str, str], list[str], dict[str, float]]:
    tempo = descriptor["tempo_bpm"]
    arousal = clamp(
        0.35 * normalized["tempo"]
        + 0.3 * normalized["energy"]
        + 0.2 * normalized["brightness"]
        + 0.15 * normalized["flux"]
    )
    mode_prior = {"major": 0.66, "minor": 0.37, "unknown": 0.5}[descriptor["mode"]]
    valence = clamp(mode_prior + 0.1 * (normalized["brightness"] - 0.5) + 0.08 * (normalized["tempo"] - 0.5))
    tension = clamp(
        0.35 * normalized["flux"]
        + 0.25 * normalized["flatness"]
        + 0.2 * (1 - descriptor["mode_confidence"])
        + 0.2 * (1 - valence)
    )
    focus = clamp(
        0.45 * (1 - normalized["onsets"])
        + 0.3 * (1 - normalized["dynamics"])
        + 0.25 * descriptor["mode_confidence"]
    )
    features = {"arousal": arousal, "valence": valence, "tension": tension, "focus": focus}
    attributes = {
        "tempo_band": "slow" if tempo < 90 else "fast" if tempo >= 110 else "mid",
        "energy_band": _band(normalized["energy"], "low", "medium", "high"),
        "valence_band": _band(valence, "dark", "neutral", "bright"),
        "tension_band": _band(tension, "calm", "watchful", "tense"),
        "focus_band": _band(focus, "loose", "steady", "focused"),
        "mode": descriptor["mode"],
        "dynamic_band": _band(normalized["dynamics"], "flat", "moderate", "wide"),
        "texture_band": _band(normalized["flatness"], "tonal", "balanced", "noisy"),
    }
    upper_source = source_file.upper()
    if "PRESENTATION" in upper_source or "INITIAL" in upper_source:
        role = "opening"
    elif "CONCLUSION" in upper_source:
        role = "closing"
    elif arousal >= 0.67 and tension >= 0.6:
        role = "pursuit"
    elif tension >= 0.62:
        role = "interrogation"
    elif focus >= 0.67 and arousal <= 0.5:
        role = "investigation"
    elif arousal <= 0.33 and tension <= 0.4:
        role = "recovery"
    else:
        role = "transition"
    attributes["role"] = role

    tags = ["legacy-radio", "tempo-" + attributes["tempo_band"], "energy-" + attributes["energy_band"]]
    tags.extend(
        [
            "valence-" + attributes["valence_band"],
            "tension-" + attributes["tension_band"],
            "focus-" + attributes["focus_band"],
            "mode-" + attributes["mode"],
            "dynamic-" + attributes["dynamic_band"],
            "texture-" + attributes["texture_band"],
            "role-" + role,
        ]
    )
    if upper_source.startswith("SONG-"):
        tags.append("case-soundtrack")
    if attributes["role"] == "opening":
        tags.append("opening")
    if attributes["role"] == "closing":
        tags.append("closing")
    return attributes, tags, features


def build_catalog(audio_dir: Path, path_prefix: str = PATH_PREFIX, expected_count: int | None = None) -> list[dict[str, Any]]:
    files = sorted(audio_dir.glob("*.mp3"), key=lambda item: item.name.lower())
    if not files:
        raise ValueError(f"no MP3 files found in {audio_dir}")
    if expected_count is not None and len(files) != expected_count:
        raise ValueError(f"expected {expected_count} MP3 files, found {len(files)}")
    raw = [(path, source_hash(path), describe(path)) for path in files]
    tempo = [item[2]["tempo_bpm"] for item in raw]
    rms = [item[2]["rms_db"] for item in raw]
    centroid = [item[2]["centroid_hz"] for item in raw]
    flux = [item[2]["spectral_flux"] for item in raw]
    flatness = [item[2]["spectral_flatness"] for item in raw]
    onsets = [item[2]["onsets_per_min"] for item in raw]
    dynamics = [item[2]["dynamic_range"] for item in raw]
    digest_occurrences: dict[str, int] = {}
    width = max(2, len(str(len(raw))))
    catalog: list[dict[str, Any]] = []
    for index, (path, digest, descriptor) in enumerate(raw):
        normalized = {
            "tempo": robust_scale(descriptor["tempo_bpm"], tempo),
            "energy": robust_scale(descriptor["rms_db"], rms),
            "brightness": robust_scale(descriptor["centroid_hz"], centroid),
            "flux": robust_scale(descriptor["spectral_flux"], flux),
            "flatness": robust_scale(descriptor["spectral_flatness"], flatness),
            "onsets": robust_scale(descriptor["onsets_per_min"], onsets),
            "dynamics": robust_scale(descriptor["dynamic_range"], dynamics),
        }
        attributes, tags, features = classify(descriptor, path.name, normalized)
        digest_occurrences[digest] = digest_occurrences.get(digest, 0) + 1
        occurrence = digest_occurrences[digest] - 1
        title = title_for_index(index, path.name)
        prepared_file = f"{index + 1:0{width}d}-{_slug(title)}.mp3"
        catalog.append(
            {
                "id": source_id(digest, occurrence),
                "title": title,
                "source_file": path.name,
                "source_sha256": digest,
                "prepared_file": prepared_file,
                "path": f"{path_prefix.rstrip('/')}/{prepared_file}",
                "duration_s": descriptor["duration_s"],
                "tempo_bpm": descriptor["tempo_bpm"],
                "features": {key: round(value, 3) for key, value in features.items()},
                "attributes": attributes,
                "tags": tags,
                "descriptors": {
                    **descriptor,
                    "normalized": {key: round(value, 3) for key, value in normalized.items()},
                },
                "analysis_confidence": round(clamp(0.45 + 0.45 * descriptor["mode_confidence"]), 3),
            }
        )
    return catalog


def write_outputs(
    catalog: list[dict[str, Any]],
    yaml_path: Path,
    json_path: Path,
    source_directory: Path | None = None,
) -> None:
    document = {
        "schema_version": "fga16-radio-song-profile-v2",
        "analysis": {
            "classifier_version": CLASSIFIER_VERSION,
            "method": "offline signal descriptors from the first 30 seconds; tempo, RMS, spectral centroid, flux, flatness, onset density and conservative chroma mode estimate",
            "sample_window_s": ANALYSIS_SECONDS,
            "normalization": "deterministic per-folder robust p10-p90 scaling; threshold bands at 0.33 and 0.67",
            "source_directory": source_directory.name if source_directory else "",
            "source_count": len(catalog),
            "scientific_basis": [
                "tempo is treated as an arousal cue, not a personality diagnosis",
                "mode, timbre and spectral descriptors are weak, interpretable proxies for valence/tension/focus",
                "all player adaptation remains bounded by the online four-dimensional radio model",
            ],
            "semantic_warning": "arousal, valence, tension and focus describe musical material; they are not diagnoses or measurements of a player",
        },
        "songs": catalog,
    }
    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    yaml_path.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")
    json_path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create deterministic static profiles for every MP3 in a folder.")
    parser.add_argument("--audio-dir", type=Path, default=Path("apps/web/public/assets/legacy/audio/archive"))
    parser.add_argument("--yaml-output", type=Path, default=Path("config/audio/song_profiles.yaml"))
    parser.add_argument("--json-output", type=Path, default=Path("apps/web/public/audio/song_profiles.json"))
    parser.add_argument("--expected-count", type=int, default=None)
    parser.add_argument("--path-prefix", default=PATH_PREFIX)
    args = parser.parse_args()
    catalog = build_catalog(args.audio_dir, path_prefix=args.path_prefix, expected_count=args.expected_count)
    write_outputs(catalog, args.yaml_output, args.json_output, source_directory=args.audio_dir)
    print(f"wrote {len(catalog)} static song profiles to {args.yaml_output} and {args.json_output}")


if __name__ == "__main__":
    main()
