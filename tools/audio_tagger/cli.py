from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import math
import tempfile
from pathlib import Path
from typing import Any

import yaml

from tools.audio_tagger.instruments import detect_catalog_segments


ROOT = Path(__file__).parents[2]
DEFAULT_CATALOG = ROOT / "config/audio/song_catalog.yaml"
DEFAULT_RULES = ROOT / "config/audio/tagging_rules.yaml"
DEFAULT_OVERRIDES = ROOT / "config/audio/song_tag_overrides.yaml"
DEFAULT_OUTPUT = ROOT / "config/audio/song_tags.yaml"
DEFAULT_JSON = ROOT / "apps/web/public/audio/song_tags.json"
DEFAULT_GRAPH = ROOT / "apps/web/public/audio/song_graph.json"
DEFAULT_CACHE = ROOT / "config/audio/.descriptor-cache.json"
DEFAULT_INSTRUMENT_SEGMENTS = ROOT / "config/audio/instrument_segments.yaml"
DEFAULT_DETAILS = ROOT / "apps/web/public/audio/song_tag_details.json"
DEFAULT_CATALOG_JSON = ROOT / "apps/web/public/audio/song_catalog.json"
DEFAULT_PROFILES = ROOT / "config/audio/song_profiles.yaml"
DEFAULT_PROFILES_JSON = ROOT / "apps/web/public/audio/song_profiles.json"
DEFAULT_INSTRUMENT_MODEL = "yamnet"
DEFAULT_MODEL_CACHE = None


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def _tempo_target(tempo_bpm: float) -> float:
    """Map the soundtrack BPM to a stable, explainable radio coordinate."""
    return _clamp((float(tempo_bpm) - 80.0) / 80.0)


def _get_path(value: dict[str, Any], path: str) -> Any:
    current: Any = value
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            raise KeyError(path)
        current = current[part]
    return current


def _membership(rule: dict[str, Any], song: dict[str, Any]) -> float:
    kind = str(rule["type"])
    if kind == "constant":
        return _clamp(float(rule["value"]))
    if kind == "categorical":
        return 1.0 if _get_path(song, str(rule["source"])) == rule["value"] else 0.0
    if kind == "ramp":
        value = float(_get_path(song, str(rule["source"])))
        start = float(rule["start"])
        end = float(rule["end"])
        if rule.get("direction", "ascending") == "descending":
            if math.isclose(start, end):
                return 1.0 if value <= start else 0.0
            return _clamp((start - value) / (start - end))
        if math.isclose(start, end):
            return 1.0 if value >= end else 0.0
        return _clamp((value - start) / (end - start))
    if kind == "mean":
        inputs = rule.get("inputs", [])
        if not inputs:
            return 0.0
        total = sum(float(item.get("weight", 1.0)) for item in inputs)
        return _clamp(sum(float(item.get("weight", 1.0)) * _membership(item["rule"], song) for item in inputs) / total)
    if kind == "product":
        result = 1.0
        for item in rule.get("inputs", []):
            result *= _membership(item, song)
        return _clamp(result)
    raise ValueError(f"unknown tagging rule type: {kind}")


def _rules_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a YAML object")
    return value


def _normalise_catalog_targets(document: dict[str, Any]) -> dict[str, Any]:
    """Return a catalog copy whose tempo targets follow the documented formula."""
    result = copy.deepcopy(document)
    for song in result.get("songs", []):
        if not isinstance(song, dict):
            continue
        target = dict(song.get("target") or {})
        target["tempo"] = round(_tempo_target(float(song["tempo_bpm"])), 2)
        song["target"] = target
    return result


def _write_json_yaml(document: dict[str, Any], yaml_path: Path, json_path: Path) -> None:
    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    yaml_path.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")
    json_path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_catalog_and_profiles(
    catalog_path: Path,
    catalog_json_path: Path,
    profiles_path: Path,
    profiles_json_path: Path,
    tags_document: dict[str, Any],
) -> None:
    catalog = _normalise_catalog_targets(_load_yaml(catalog_path))
    _write_json_yaml(catalog, catalog_path, catalog_json_path)
    tagged_by_id = {str(song["id"]): song for song in tags_document["songs"]}
    profiles = {"schema_version": "fga16-radio-song-profile-v2"}
    profiles["analysis"] = {
        "classifier_version": "fga-radio-tagger-v1",
        "method": "canonical song catalogue plus deterministic descriptors and declarative memberships",
        "source_catalog": "config/audio/song_catalog.yaml",
        "catalog_version": catalog.get("catalog_version", "unknown"),
    }
    profiles["songs"] = []
    for source in catalog["songs"]:
        song = copy.deepcopy(source)
        tagged = tagged_by_id.get(str(source["id"]))
        if tagged is None:
            raise ValueError(f"missing generated tags for {source['id']}")
        for key in ("tags", "features", "descriptors", "memberships", "instrument_memberships", "target", "vector", "override"):
            if key in tagged:
                song[key] = copy.deepcopy(tagged[key])
        profiles["songs"].append(song)
    _write_json_yaml(profiles, profiles_path, profiles_json_path)


def _load_analyzer():
    path = ROOT / "scripts/analyze_audio_catalog.py"
    spec = importlib.util.spec_from_file_location("fga_audio_analyzer", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load analyzer: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _descriptors(song: dict[str, Any], audio_dir: Path, cache: dict[str, Any]) -> dict[str, Any]:
    digest = str(song.get("source_sha256", ""))
    cached = cache.get(digest)
    if isinstance(cached, dict):
        return cached
    existing = song.get("descriptors")
    if isinstance(existing, dict):
        cache[digest] = existing
        return existing
    source = audio_dir / str(song["source_file"])
    if not source.is_file():
        source = ROOT / "apps/web/public/assets/audio" / str(song["prepared_file"])
    descriptor = _load_analyzer().describe(source)
    cache[digest] = descriptor
    return descriptor


def _feature_vector(song: dict[str, Any], memberships: dict[str, float | None]) -> list[float]:
    descriptor = song["descriptors"]
    normalized = descriptor.get("normalized", {})
    base = song["features"]
    values = [base[key] for key in ("arousal", "valence", "tension", "focus")]
    values.extend(float(normalized.get(key, 0.5)) for key in ("tempo", "energy", "brightness", "flux", "flatness", "onsets", "dynamics"))
    # Missing instrument evidence is represented as null in the public
    # contract. The numeric vector keeps a stable shape for consumers, but
    # unavailable instrument dimensions are neutral and receive zero graph
    # weight below; they are never interpreted as detected absence.
    values.extend(0.0 if memberships[key] is None else memberships[key] for key in memberships)
    return [round(_clamp(value), 6) for value in values]


def aggregate_instrument_segments(segments: list[dict[str, Any]], duration_s: float, *, min_confidence: float = 0.5) -> tuple[dict[str, float], dict[str, float]]:
    """Return deterministic presence memberships and percentages from time segments.

    Overlapping detections for one instrument are unioned, so a layered passage
    cannot inflate the percentage beyond the analysed duration.  The function
    intentionally reports no estimate when no approved segment classifier has
    supplied segments; it never infers instruments from filenames or heuristics.
    """
    duration = max(0.0, float(duration_s))
    intervals: dict[str, list[tuple[float, float]]] = {}
    confidence_totals: dict[str, list[float]] = {}
    for raw in segments:
        instrument = str(raw.get("instrument", "")).strip().lower()
        start = float(raw.get("start_s", 0.0))
        end = float(raw.get("end_s", 0.0))
        confidence = _clamp(float(raw.get("confidence", 1.0)))
        if not instrument or end <= start or confidence < min_confidence or duration <= 0:
            continue
        start = max(0.0, min(duration, start))
        end = max(0.0, min(duration, end))
        if end <= start:
            continue
        intervals.setdefault(instrument, []).append((start, end))
        confidence_totals.setdefault(instrument, []).append(confidence)
    percentages: dict[str, float] = {}
    memberships: dict[str, float] = {}
    for instrument in sorted(intervals):
        merged: list[list[float]] = []
        for start, end in sorted(intervals[instrument]):
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], end)
            else:
                merged.append([start, end])
        covered = sum(end - start for start, end in merged)
        percentage = round(100.0 * covered / duration, 2)
        percentages[instrument] = percentage
        memberships[instrument] = round(_clamp(covered / duration), 4)
    return memberships, percentages


def _instrument_record(document: dict[str, Any], song: dict[str, Any]) -> dict[str, Any]:
    records = document.get("songs", {})
    if not isinstance(records, dict):
        return {}
    record = records.get(song.get("id")) or records.get(song.get("prepared_file"))
    return record if isinstance(record, dict) else {}


def generate(*, catalog_path: Path, rules_path: Path, overrides_path: Path, output_path: Path, json_path: Path, cache_path: Path, instrument_segments_path: Path = DEFAULT_INSTRUMENT_SEGMENTS, details_path: Path = DEFAULT_DETAILS) -> dict[str, Any]:
    catalog = _normalise_catalog_targets(_load_yaml(catalog_path))
    rules = _load_yaml(rules_path)
    overrides = _load_yaml(overrides_path)
    instrument_document = _load_yaml(instrument_segments_path) if instrument_segments_path.is_file() else {"status": "not_available", "method": "none", "songs": {}}
    songs = catalog.get("songs")
    if not isinstance(songs, list) or not songs:
        raise ValueError(f"{catalog_path}: songs must be a non-empty list")
    cache = _load_yaml(cache_path) if cache_path.is_file() else {}
    if not isinstance(cache, dict):
        cache = {}
    vocabulary = [str(item) for item in rules.get("vocabulary", [])]
    instrument_vocabulary = [str(item) for item in rules.get("instrument_vocabulary", [])]
    if len(vocabulary) != len(set(vocabulary)) or not vocabulary:
        raise ValueError("tagging vocabulary must be non-empty and unique")
    generated: list[dict[str, Any]] = []
    details: dict[str, Any] = {"schema_version": "fga-radio-song-tag-details-v1", "tool_version": "fga-radio-tagger-v1", "songs": {}}
    audio_dir = ROOT / "apps/web/public/assets/audio"
    for raw in songs:
        song = dict(raw)
        song["descriptors"] = _descriptors(song, audio_dir, cache)
        memberships = {key: round(_membership(rule, song), 2) for key, rule in rules["rules"].items()}
        override = overrides.get("overrides", {}).get(song["id"], {})
        if override:
            for key, value in override.get("memberships", {}).items():
                if key not in memberships:
                    raise ValueError(f"override for unknown membership {key}")
                memberships[key] = round(_clamp(float(value)), 2)
        instrument_record = _instrument_record(instrument_document, song)
        instrument_available = str(instrument_document.get("status", "not_available")).lower() == "available"
        if instrument_available:
            instrument_memberships, instrument_time_percent = aggregate_instrument_segments(
                list(instrument_record.get("segments", [])), float(song.get("duration_s", 0.0)),
                min_confidence=float(instrument_record.get("min_confidence", instrument_document.get("min_confidence", 0.5))),
            )
            for instrument in instrument_vocabulary:
                instrument_memberships.setdefault(instrument, 0.0)
                instrument_time_percent.setdefault(instrument, 0.0)
        else:
            instrument_memberships = {instrument: None for instrument in instrument_vocabulary}
            instrument_time_percent = {instrument: None for instrument in instrument_vocabulary}
        song["instrument_memberships"] = instrument_memberships
        details["songs"][song["id"]] = {
            "prepared_file": song["prepared_file"],
            "status": str(instrument_document.get("status", "not_available")),
            "method": str(instrument_document.get("method", "none")),
            "segments": list(instrument_record.get("segments", [])),
            "instrument_time_percent": instrument_time_percent,
        }
        descriptor_normalized = song["descriptors"].get("normalized", {})
        descriptor_view = {
            "tempo_bpm": round(float(song["descriptors"].get("tempo_bpm", 0.0)), 2),
            "rms_db": round(float(song["descriptors"].get("rms_db", 0.0)), 2),
            "spectral_flux": round(float(song["descriptors"].get("spectral_flux", 0.0)), 5),
            "spectral_flatness": round(float(song["descriptors"].get("spectral_flatness", 0.0)), 5),
            "dynamic_range": round(float(song["descriptors"].get("dynamic_range", 0.0)), 5),
            "onsets_per_min": round(float(song["descriptors"].get("onsets_per_min", 0.0)), 2),
            "mode": str(song["descriptors"].get("mode", "unknown")),
            "normalized": {
                key: round(float(value), 6)
                for key, value in sorted(descriptor_normalized.items())
            },
        }
        generated.append({
            "id": song["id"],
            "title": song["title"],
            "slug": str(song.get("slug", song["title"]).lower().replace(" ", "-")),
            "file": song["path"],
            "source_file": song["source_file"],
            "sha256": song.get("source_sha256", ""),
            "source_sha256": song.get("source_sha256", ""),
            "prepared_file": song["prepared_file"],
            "path": song["path"],
            "role": str(song.get("role", "radio_gameplay")),
            "tags": list(song.get("tags", [])),
            "features": {key: round(float(value), 3) for key, value in song["features"].items()},
            "descriptors": descriptor_view,
            "memberships": memberships,
            "instrument_memberships": instrument_memberships,
            "target": {
                "tempo": round(_tempo_target(float(song["tempo_bpm"])), 2),
                "energy": round(_clamp(float(descriptor_normalized.get("energy", song["features"]["arousal"]))), 2),
                "tension": round(_clamp(float(song["features"]["tension"])), 2),
            },
            "vector": _feature_vector(song, memberships | {f"instrument:{key}": value for key, value in instrument_memberships.items()}),
            "override": override or None,
        })
    document = {
        "schema_version": "fga-radio-song-tags-v1",
        "tool_version": "fga-radio-tagger-v1",
        "rules_hash": _rules_hash(rules_path),
        "vocabulary": vocabulary,
        "instrument_vocabulary": instrument_vocabulary,
        "instrument_detection": {
            "status": str(instrument_document.get("status", "not_available")),
            "method": str(instrument_document.get("method", "none")),
            "source": str(instrument_document.get("source", "")),
            "model_id": str(instrument_document.get("model_id", "none")),
            "model_sha256": str(instrument_document.get("model_sha256", "")),
            "note": str(instrument_document.get("note", "Instrument percentages require approved time-segment detections; no heuristic estimate is emitted.")),
        },
        "songs": generated,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    details_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")
    json_path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    cache_path.write_text(json.dumps(cache, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    details_path.write_text(json.dumps(details, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return document


def generate_instrument_segments(*, catalog_path: Path, output_path: Path, model_name: str, model_cache: Path | None, threshold: float) -> None:
    catalog = _load_yaml(catalog_path)
    songs = catalog.get("songs")
    if not isinstance(songs, list) or not songs:
        raise ValueError(f"{catalog_path}: songs must be a non-empty list")
    audio_root = ROOT / "apps/web/public/assets/audio"
    document = detect_catalog_segments(songs, audio_root, model_name, cache_dir=model_cache, threshold=threshold)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")


def write_unavailable_instrument_segments(output_path: Path) -> None:
    output_path.write_text(
        yaml.safe_dump(
            {
                "schema_version": "fga-instrument-segments-v1",
                "status": "not_available",
                "method": "none",
                "model_id": "none",
                "model_sha256": "",
                "source": "",
                "min_confidence": 0.5,
                "note": "No instrument model selected; instrument values are unknown.",
                "songs": {},
            },
            sort_keys=False,
            allow_unicode=True,
        ),
        encoding="utf-8",
    )


def _cosine(left: list[float], right: list[float], *, music_weight: float = 1.0, instrument_weight: float = 0.0) -> float:
    instrument_start = max(0, min(len(left), len(right)) - 10) if instrument_weight > 0 else min(len(left), len(right))
    weights = [music_weight if index < instrument_start else instrument_weight for index in range(min(len(left), len(right)))]
    dot = sum(weight * a * b for weight, a, b in zip(weights, left, right))
    left_norm = math.sqrt(sum(weight * a * a for weight, a in zip(weights, left)))
    right_norm = math.sqrt(sum(weight * b * b for weight, b in zip(weights, right)))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return _clamp((dot / (left_norm * right_norm) + 1) / 2)


def build_graph(tags_path: Path, output_path: Path, k: int) -> dict[str, Any]:
    document = _load_yaml(tags_path)
    songs = [song for song in document.get("songs", []) if song.get("role") != "other"]
    instrument_status = str(document.get("instrument_detection", {}).get("status", "not_available")).lower()
    graph_weights = {"music": 0.7, "instruments": 0.3} if instrument_status == "available" else {"music": 1.0, "instruments": 0.0}
    nodes = [{"id": song["id"], "title": song["title"], "role": song["role"], "memberships": song["memberships"], "vector": song["vector"]} for song in songs]
    edges: list[dict[str, Any]] = []
    for source in nodes:
        candidates = sorted(
            ((round(_cosine(source["vector"], target["vector"], music_weight=graph_weights["music"], instrument_weight=graph_weights["instruments"]), 6), target["id"]) for target in nodes if target["id"] != source["id"]),
            key=lambda item: (-item[0], item[1]),
        )[:max(1, k)]
        for weight, target_id in candidates:
            edges.append({"source": source["id"], "target": target_id, "weight": weight})
    graph = {"schema_version": "fga-radio-song-graph-v2", "source_tags_schema": document["schema_version"], "k": k, "graph_weights": graph_weights, "nodes": nodes, "edges": sorted(edges, key=lambda edge: (edge["source"], edge["target"]))}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(graph, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return graph


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate deterministic FGA radio memberships and song graph.")
    parser.add_argument("command", choices=("generate", "check", "graph"))
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--rules", type=Path, default=DEFAULT_RULES)
    parser.add_argument("--overrides", type=Path, default=DEFAULT_OVERRIDES)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--json-output", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--instrument-segments", type=Path, default=DEFAULT_INSTRUMENT_SEGMENTS)
    parser.add_argument("--graph-output", type=Path, default=DEFAULT_GRAPH)
    parser.add_argument("--details-output", type=Path, default=DEFAULT_DETAILS)
    parser.add_argument("--catalog-json", type=Path, default=DEFAULT_CATALOG_JSON)
    parser.add_argument("--profiles-output", type=Path, default=DEFAULT_PROFILES)
    parser.add_argument("--profiles-json", type=Path, default=DEFAULT_PROFILES_JSON)
    parser.add_argument("--instrument-model", choices=("none", "yamnet"), default=DEFAULT_INSTRUMENT_MODEL)
    parser.add_argument("--model-cache", type=Path, default=DEFAULT_MODEL_CACHE)
    parser.add_argument("--instrument-threshold", type=float, default=0.35)
    parser.add_argument("--k", type=int, default=4)
    args = parser.parse_args()
    if args.command in ("generate", "check"):
        if args.command == "check":
            with tempfile.TemporaryDirectory(prefix="fga-tag-check-") as temp_dir:
                temp = Path(temp_dir)
                document = generate(catalog_path=args.catalog, rules_path=args.rules, overrides_path=args.overrides, output_path=temp / "song_tags.yaml", json_path=temp / "song_tags.json", cache_path=temp / "cache.json", details_path=temp / "song_tag_details.json", instrument_segments_path=args.instrument_segments)
                graph = build_graph(temp / "song_tags.yaml", temp / "song_graph.json", args.k)
                expected_catalog = _normalise_catalog_targets(_load_yaml(args.catalog))
                _write_json_yaml(expected_catalog, temp / "song_catalog.yaml", temp / "song_catalog.json")
                _write_catalog_and_profiles(temp / "song_catalog.yaml", temp / "song_catalog.json", temp / "song_profiles.yaml", temp / "song_profiles.json", document)
                expected_paths = ((args.output, temp / "song_tags.yaml"), (args.json_output, temp / "song_tags.json"), (args.graph_output, temp / "song_graph.json"), (args.details_output, temp / "song_tag_details.json"), (args.catalog, temp / "song_catalog.yaml"), (args.catalog_json, temp / "song_catalog.json"), (args.profiles_output, temp / "song_profiles.yaml"), (args.profiles_json, temp / "song_profiles.json"))
                if any(not actual.is_file() or actual.read_bytes() != generated.read_bytes() for actual, generated in expected_paths):
                    raise SystemExit("audio tag outputs are stale; run generate and commit the deterministic output")
        else:
            if args.instrument_model != "none":
                generate_instrument_segments(
                    catalog_path=args.catalog,
                    output_path=args.instrument_segments,
                    model_name=args.instrument_model,
                    model_cache=args.model_cache,
                    threshold=args.instrument_threshold,
                )
                instrument_segments_path = args.instrument_segments
                document = generate(catalog_path=args.catalog, rules_path=args.rules, overrides_path=args.overrides, cache_path=args.cache, details_path=args.details_output, instrument_segments_path=instrument_segments_path, output_path=args.output, json_path=args.json_output)
            else:
                with tempfile.TemporaryDirectory(prefix="fga-no-instrument-model-") as temp_dir:
                    instrument_segments_path = Path(temp_dir) / "instrument_segments.yaml"
                    write_unavailable_instrument_segments(instrument_segments_path)
                    document = generate(catalog_path=args.catalog, rules_path=args.rules, overrides_path=args.overrides, cache_path=args.cache, details_path=args.details_output, instrument_segments_path=instrument_segments_path, output_path=args.output, json_path=args.json_output)
            _write_catalog_and_profiles(args.catalog, args.catalog_json, args.profiles_output, args.profiles_json, document)
            graph = build_graph(args.output, args.graph_output, args.k)
        print(f"{args.command}: {len(document['songs'])} songs, {len(graph['edges'])} graph edges")
    else:
        graph = build_graph(args.output, args.graph_output, args.k)
        print(f"graph: {len(graph['nodes'])} nodes, {len(graph['edges'])} directed edges")


if __name__ == "__main__":
    main()
