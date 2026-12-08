from __future__ import annotations

import json
from pathlib import Path

import yaml


ROOT = Path(__file__).parents[2]
YAML_PATH = ROOT / "config/audio/song_profiles.yaml"
JSON_PATH = ROOT / "apps/web/public/audio/song_profiles.json"
AUDIO_DIR = ROOT / "apps/web/public/assets/audio"


def test_static_catalog_has_one_profile_for_each_canonical_track() -> None:
    yaml_document = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    json_document = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    assert yaml_document["schema_version"] == "fga16-radio-song-profile-v2"
    assert json_document["schema_version"] == "fga16-radio-song-profile-v2"
    assert len(yaml_document["songs"]) == 60
    assert len(json_document["songs"]) == 60
    assert {song["id"] for song in yaml_document["songs"]} == {song["id"] for song in json_document["songs"]}


def test_static_catalog_points_only_to_existing_audio_and_bounded_features() -> None:
    document = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    songs = document["songs"]

    assert len({song["id"] for song in songs}) == len(songs)
    radio_files = {path.name for path in AUDIO_DIR.glob("*.mp3")}
    assert {song["prepared_file"] for song in songs}.issubset(radio_files)
    assert len({song["title"] for song in songs}) == len(songs)
    assert all(len(song["tags"]) >= 10 for song in songs)
    for song in songs:
        assert song["duration_s"] > 0
        assert song["tempo_bpm"] > 0
        assert 0 <= song["analysis_confidence"] <= 1
        assert set(song["features"]) == {"arousal", "valence", "tension", "focus"}
        assert all(0 <= value <= 1 for value in song["features"].values())
        assert set(song["attributes"]) == {
            "tempo_band",
            "energy_band",
            "valence_band",
            "tension_band",
            "focus_band",
            "mode",
            "dynamic_band",
            "texture_band",
            "role",
        }
        assert song["path"].startswith("/assets/audio/")
        assert song["path"].endswith(song["prepared_file"])
        expected_role = {
            "00-the-alibi-that-blinked.mp3": "menu",
            "05-the-witness-wore-plaid.mp3": "case_open",
            "35-a-motive-in-three-easy-payments.mp3": "case_close",
        }.get(song["prepared_file"], "radio_gameplay")
        assert song["role"] == expected_role


def test_narrative_audio_roles_have_their_declared_emotional_contracts() -> None:
    document = yaml.safe_load((ROOT / "config/audio/song_tags.yaml").read_text(encoding="utf-8"))
    songs = {song["role"]: song for song in document["songs"]}

    assert songs["menu"]["prepared_file"].startswith("00-")
    assert songs["case_open"]["memberships"]["slow"] >= 0.75
    assert songs["case_open"]["memberships"]["sad"] >= 0.75
    assert songs["case_close"]["memberships"]["slow"] >= 0.75
    assert songs["case_close"]["memberships"]["joyful"] >= 0.45
    assert songs["case_open"]["memberships"]["joyful"] < 0.25
    assert songs["case_close"]["memberships"]["sad"] < 0.25


def test_generated_tag_document_is_bounded_and_instrument_status_is_honest() -> None:
    document = yaml.safe_load((ROOT / "config/audio/song_tags.yaml").read_text(encoding="utf-8"))

    assert document["instrument_detection"]["status"] == "available"
    instrument_values = [
        value
        for song in document["songs"]
        for value in song["instrument_memberships"].values()
    ]
    assert all(0 <= value <= 1 for value in instrument_values)
    assert any(value > 0 for value in instrument_values)
    assert all(
        0 <= value <= 1
        for song in document["songs"]
        for value in song["memberships"].values()
    )
    details = json.loads((ROOT / "apps/web/public/audio/song_tag_details.json").read_text(encoding="utf-8"))
    percentages = [value for song in details["songs"].values() for value in song["instrument_time_percent"].values()]
    assert all(0 <= value <= 100 for value in percentages)
    assert any(value > 0 for value in percentages)

    graph = json.loads((ROOT / "apps/web/public/audio/song_graph.json").read_text(encoding="utf-8"))
    assert graph["graph_weights"] == {"music": 0.7, "instruments": 0.3}


def test_catalog_and_profiles_tempo_targets_are_derived_from_bpm() -> None:
    catalog = yaml.safe_load((ROOT / "config/audio/song_catalog.yaml").read_text(encoding="utf-8"))
    profiles = yaml.safe_load((ROOT / "config/audio/song_profiles.yaml").read_text(encoding="utf-8"))
    catalog_json = json.loads((ROOT / "apps/web/public/audio/song_catalog.json").read_text(encoding="utf-8"))
    profiles_json = json.loads((ROOT / "apps/web/public/audio/song_profiles.json").read_text(encoding="utf-8"))

    def expected(tempo_bpm: float) -> float:
        return round(max(0.0, min(1.0, (tempo_bpm - 80.0) / 80.0)), 2)

    for document in (catalog, profiles, catalog_json, profiles_json):
        for song in document["songs"]:
            assert song["target"]["tempo"] == expected(song["tempo_bpm"])
