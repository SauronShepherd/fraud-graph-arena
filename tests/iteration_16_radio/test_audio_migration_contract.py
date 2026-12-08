from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml


ROOT = Path(__file__).parents[2]
AUDIO = ROOT / "apps/web/public/assets/audio"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_audio_layout_is_flat_zero_based_and_hashed() -> None:
    numbered = sorted(path.name for path in AUDIO.glob("*.mp3") if path.name[:2].isdigit())
    assert len(numbered) == 65
    assert [int(name[:2]) for name in numbered] == list(range(65))
    assert not (AUDIO / "archive").exists()
    assert not (ROOT / "apps/web/public/assets/legacy/audio").exists()
    assert all(path.name[:2].isdigit() for path in AUDIO.glob("*.mp3"))
    manifest = json.loads((ROOT / "reports/audio-migration/00-audio-manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["entries"]) == 65
    for entry in manifest["entries"]:
        target = ROOT / entry["destination"]
        assert target.is_file()
        assert digest(target) == entry["sha256"]


def test_canonical_catalog_and_browser_projection_match() -> None:
    yaml_document = yaml.safe_load((ROOT / "config/audio/song_catalog.yaml").read_text(encoding="utf-8"))
    json_document = json.loads((ROOT / "apps/web/public/audio/song_catalog.json").read_text(encoding="utf-8"))
    assert yaml_document == json_document
    assert yaml_document["schema_version"] == "fga-radio-song-catalog-v1"
    assert len(yaml_document["songs"]) == 60
    assert all(not str(song["id"]).startswith("legacy_") for song in yaml_document["songs"])
    assert all("legacy" not in str(tag) for song in yaml_document["songs"] for tag in song.get("tags", []))
    assert [song["role"] for song in yaml_document["songs"]].count("menu") == 1
    assert yaml_document["songs"][0]["prepared_file"].startswith("00-")
    assert {song["role"] for song in yaml_document["songs"]} >= {"menu", "case_open", "case_close", "radio_gameplay"}


def test_tag_outputs_include_verified_instrument_evidence_and_graph_weights() -> None:
    tags = yaml.safe_load((ROOT / "config/audio/song_tags.yaml").read_text(encoding="utf-8"))
    graph = json.loads((ROOT / "apps/web/public/audio/song_graph.json").read_text(encoding="utf-8"))
    assert tags["instrument_detection"]["status"] == "available"
    assert tags["instrument_detection"]["model_id"] == "yamnet-onnx-audioset-v1"
    assert len(tags["instrument_detection"]["model_sha256"]) == 64
    assert len(graph["nodes"]) == 60
    assert {node["role"] for node in graph["nodes"]} >= {"menu", "case_open", "case_close", "radio_gameplay"}
    assert all(edge["source"] != edge["target"] and 0 <= edge["weight"] <= 1 for edge in graph["edges"])
    assert graph["graph_weights"] == {"music": 0.7, "instruments": 0.3}


def test_runtime_narrative_cues_use_canonical_role_tracks() -> None:
    source = (ROOT / "apps/web/src/narrative/audioSources.ts").read_text(encoding="utf-8")
    assert '"radio-case-open": "/assets/audio/05-the-witness-wore-plaid.mp3"' in source
    assert '"radio-case-close": "/assets/audio/35-a-motive-in-three-easy-payments.mp3"' in source
