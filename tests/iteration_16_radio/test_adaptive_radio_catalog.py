from __future__ import annotations

import json
from pathlib import Path

import yaml


ROOT = Path(__file__).parents[2]
YAML_PATH = ROOT / "config/audio/song_profiles.yaml"
JSON_PATH = ROOT / "apps/web/public/audio/song_profiles.json"
AUDIO_DIR = ROOT / "apps/web/public/assets/legacy/audio/archive"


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
    assert {song["prepared_file"] for song in songs} == {path.name for path in AUDIO_DIR.glob("*.mp3")}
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
        assert song["path"].startswith("/assets/legacy/audio/archive/")
        assert song["path"].endswith(song["prepared_file"])
