"""Local, downloadable instrument detector for the development tagger.

Model weights are never stored in the repository. The selected model is
downloaded to a user cache, verified against the pinned SHA-256, and used to
write only derived time segments to ``config/audio/instrument_segments.yaml``.
"""

from __future__ import annotations

import csv
import hashlib
import os
import subprocess
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True)
class InstrumentModelSpec:
    model_id: str
    revision: str
    model_url: str
    class_map_url: str
    model_sha256: str
    class_map_sha256: str
    license: str
    sample_rate: int = 16_000
    frame_seconds: float = 0.96
    hop_seconds: float = 0.48


YAMNET = InstrumentModelSpec(
    model_id="yamnet-onnx-audioset-v1",
    revision="8a60ee8ab77a3306461331f5011a1df603f4b38b",
    model_url="https://huggingface.co/rostrumstudios/yamnet/resolve/8a60ee8ab77a3306461331f5011a1df603f4b38b/yamnet.onnx?download=true",
    class_map_url="https://huggingface.co/rostrumstudios/yamnet/resolve/8a60ee8ab77a3306461331f5011a1df603f4b38b/yamnet_class_map.csv?download=true",
    model_sha256="1510041dce24a2e9e84ec546807ac408ae496da6d1ed41bc3ccba649623f8e19",
    class_map_sha256="cdf24d193e196d9e95912a2667051ae203e92a2ba09449218ccb40ef787c6df2",
    license="Apache-2.0",
)

MODEL_REGISTRY = {YAMNET.model_id: YAMNET, "yamnet": YAMNET}
NO_MODEL = "none"

TARGET_CLASSES: dict[str, tuple[str, ...]] = {
    "inst_piano": ("Piano", "Electric piano"),
    "inst_acoustic_guitar": ("Acoustic guitar", "Steel guitar, slide guitar"),
    "inst_electric_guitar": ("Electric guitar",),
    "inst_bass": ("Bass guitar", "Double bass"),
    "inst_drums": ("Drum kit", "Drum machine", "Drum", "Snare drum", "Bass drum"),
    "inst_strings": ("Bowed string instrument", "String section"),
    "inst_brass": ("Brass instrument",),
    "inst_woodwind": ("Wind instrument, woodwind instrument",),
    "inst_synth": ("Synthesizer",),
    "inst_voice": ("Singing", "Vocal music", "Child singing", "Synthetic singing"),
}


def default_model_cache() -> Path:
    root = os.environ.get("FGA_AUDIO_MODEL_CACHE")
    if root:
        return Path(root)
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local")) / "fga-audio-tagger" / "models"
    return Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "fga-audio-tagger" / "models"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _download_verified(url: str, destination: Path, expected_sha256: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_file() and _sha256(destination) == expected_sha256:
        return
    with tempfile.NamedTemporaryFile(prefix=destination.name + ".", dir=destination.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "fga-audio-tagger/1.0"})
        with urllib.request.urlopen(request, timeout=120) as response, temporary.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
        actual = _sha256(temporary)
        if actual != expected_sha256:
            raise RuntimeError(f"downloaded file hash mismatch for {url}: {actual} != {expected_sha256}")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def ensure_model(model_name: str, cache_dir: Path | None = None) -> tuple[InstrumentModelSpec, Path, Path]:
    if model_name == NO_MODEL:
        raise ValueError("instrument model 'none' cannot run detection")
    try:
        spec = MODEL_REGISTRY[model_name]
    except KeyError as exc:
        raise ValueError(f"unknown instrument model {model_name!r}; choose from none, yamnet") from exc
    cache = (cache_dir or default_model_cache()) / spec.model_id
    model_path = cache / "yamnet.onnx"
    class_map_path = cache / "yamnet_class_map.csv"
    _download_verified(spec.model_url, model_path, spec.model_sha256)
    _download_verified(spec.class_map_url, class_map_path, spec.class_map_sha256)
    return spec, model_path, class_map_path


def _class_indices(class_map_path: Path) -> dict[str, int]:
    with class_map_path.open(encoding="utf-8", newline="") as handle:
        rows = csv.DictReader(handle)
        return {row["display_name"]: int(row["index"]) for row in rows}


def _ffmpeg() -> str:
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as exc:
        raise RuntimeError("instrument detection needs imageio-ffmpeg") from exc


def _decode(path: Path, sample_rate: int) -> np.ndarray:
    result = subprocess.run(
        [_ffmpeg(), "-hide_banner", "-loglevel", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sample_rate), "-f", "f32le", "pipe:1"],
        check=True,
        capture_output=True,
    )
    return np.frombuffer(result.stdout, dtype=np.float32)


def detect_song_segments(path: Path, spec: InstrumentModelSpec, model_path: Path, class_map_path: Path, *, threshold: float = 0.35) -> list[dict[str, Any]]:
    """Return confidence-filtered instrument segments for one audio file."""
    try:
        import onnxruntime as ort
    except ImportError as exc:
        raise RuntimeError("instrument detection needs onnxruntime; install tools/audio_tagger/requirements.txt") from exc
    waveform = _decode(path, spec.sample_rate)
    if waveform.size == 0:
        return []
    session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    output = session.run(None, {session.get_inputs()[0].name: waveform})[0]
    labels = _class_indices(class_map_path)
    target_indices = {target: [labels[name] for name in names if name in labels] for target, names in TARGET_CLASSES.items()}
    segments: list[dict[str, Any]] = []
    for frame_index, frame_scores in enumerate(output):
        start = round(frame_index * spec.hop_seconds, 3)
        end = round(start + spec.frame_seconds, 3)
        for target, indices in target_indices.items():
            if not indices:
                continue
            confidence = float(max(float(frame_scores[index]) for index in indices))
            if confidence >= threshold:
                segments.append({"instrument": target, "start_s": start, "end_s": end, "confidence": round(confidence, 4)})
    return segments


def detect_catalog_segments(songs: list[dict[str, Any]], audio_root: Path, model_name: str, *, cache_dir: Path | None = None, threshold: float = 0.35) -> dict[str, Any]:
    spec, model_path, class_map_path = ensure_model(model_name, cache_dir)
    songs_output: dict[str, dict[str, Any]] = {}
    for song in songs:
        path = audio_root / str(song["prepared_file"])
        songs_output[str(song["id"])] = {"segments": detect_song_segments(path, spec, model_path, class_map_path, threshold=threshold)}
    return {
        "schema_version": "fga-instrument-segments-v1",
        "status": "available",
        "method": "yamnet-onnx",
        "model_id": spec.model_id,
        "model_revision": spec.revision,
        "model_sha256": spec.model_sha256,
        "class_map_sha256": spec.class_map_sha256,
        "license": spec.license,
        "source": spec.model_url.split("?")[0],
        "min_confidence": threshold,
        "note": "Segments are derived locally from pinned YAMNet/AudioSet scores; model weights remain in the user cache.",
        "songs": songs_output,
    }


def unavailable_reason() -> str:
    return "No instrument model selected. Choose --instrument-model yamnet to download the pinned CPU model to the local cache."
