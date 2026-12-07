"""Build the canonical, enriched radio catalogue from the legacy profile import.

This is a deterministic migration command.  The resulting ``song_catalog`` is
the source consumed by the tagger and browser projections; ``song_profiles`` is
kept only as a compatibility projection for older tools.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).parents[2]
DEFAULT_SOURCE = ROOT / "config/audio/song_profiles.yaml"
DEFAULT_YAML = ROOT / "config/audio/song_catalog.yaml"
DEFAULT_JSON = ROOT / "apps/web/public/audio/song_catalog.json"


def build(source: Path, yaml_output: Path, json_output: Path) -> dict[str, Any]:
    document = yaml.safe_load(source.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or not isinstance(document.get("songs"), list):
        raise ValueError(f"{source}: expected an object with songs")
    songs: list[dict[str, Any]] = []
    for raw in document["songs"]:
        song = dict(raw)
        song["file"] = str(song.get("path") or song.get("file") or "")
        song["path"] = song["file"]
        song["sha256"] = str(song.get("source_sha256") or song.get("sha256") or "")
        song["source_sha256"] = song["sha256"]
        song["slug"] = str(song.get("slug") or song["title"].lower().replace(" ", "-"))
        song["role"] = str(song.get("role") or "radio_gameplay")
        required = ("id", "title", "slug", "file", "duration_s", "sha256", "source_file", "role")
        missing = [key for key in required if key not in song or song[key] in (None, "")]
        if missing:
            raise ValueError(f"{source}: {song.get('id', '<unknown>')} missing {missing}")
        songs.append(song)
    result = {
        "schema_version": "fga-radio-song-catalog-v1",
        "catalog_version": "fga-radio-catalog-v5",
        "audio_directory": "apps/web/public/assets/legacy/audio",
        "source_profile_schema": str(document.get("schema_version", "unknown")),
        "songs": songs,
    }
    yaml_output.parent.mkdir(parents=True, exist_ok=True)
    json_output.parent.mkdir(parents=True, exist_ok=True)
    yaml_output.write_text(yaml.safe_dump(result, sort_keys=False, allow_unicode=True), encoding="utf-8")
    json_output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--yaml-output", type=Path, default=DEFAULT_YAML)
    parser.add_argument("--json-output", type=Path, default=DEFAULT_JSON)
    args = parser.parse_args()
    result = build(args.source, args.yaml_output, args.json_output)
    print(f"catalog: {len(result['songs'])} songs")


if __name__ == "__main__":
    main()
