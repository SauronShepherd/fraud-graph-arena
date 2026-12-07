from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml


ROOT = Path(__file__).parents[2]
AUDIO = ROOT / "apps/web/public/assets/legacy/audio"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_audio_layout_is_flat_zero_based_and_hashed() -> None:
    numbered = sorted(path.name for path in AUDIO.glob("*.mp3") if path.name[:2].isdigit())
    assert len(numbered) == 60
    assert [int(name[:2]) for name in numbered] == list(range(60))
    assert not (AUDIO / "archive").exists()
    assert {path.name for path in AUDIO.glob("*.mp3")} >= {
        "other-navigation-theme.mp3", "case-open-p1.mp3", "case-close-p1.mp3",
        "case-open-p2.mp3", "case-close-p2.mp3",
    }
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
    assert [song["role"] for song in yaml_document["songs"]].count("menu") == 1
    assert yaml_document["songs"][0]["prepared_file"].startswith("00-")
    assert {song["role"] for song in yaml_document["songs"]} >= {"menu", "case_open", "case_close", "radio_gameplay"}


def test_tag_outputs_have_no_instrument_fiction_and_graph_includes_low_weight_narrative_cues() -> None:
    tags = yaml.safe_load((ROOT / "config/audio/song_tags.yaml").read_text(encoding="utf-8"))
    graph = json.loads((ROOT / "apps/web/public/audio/song_graph.json").read_text(encoding="utf-8"))
    assert tags["instrument_detection"]["status"] == "not_available"
    assert len(graph["nodes"]) == 60
    assert {node["role"] for node in graph["nodes"]} >= {"menu", "case_open", "case_close", "radio_gameplay"}
    assert all(edge["source"] != edge["target"] and 0 <= edge["weight"] <= 1 for edge in graph["edges"])
    assert graph["graph_weights"] == {"music": 1.0, "instruments": 0.0}


def test_runtime_narrative_cues_use_canonical_role_tracks() -> None:
    source = (ROOT / "apps/web/src/narrative/legacyAssets.ts").read_text(encoding="utf-8")
    assert '"radio-case-open": "/assets/legacy/audio/05-the-witness-wore-plaid.mp3"' in source
    assert '"radio-case-close": "/assets/legacy/audio/35-a-motive-in-three-easy-payments.mp3"' in source
