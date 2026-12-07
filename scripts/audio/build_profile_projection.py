"""Write the backwards-compatible ``song_profiles`` projection."""

from __future__ import annotations

import argparse
import json
from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).parents[2]
DEFAULT_CATALOG = ROOT / "config/audio/song_catalog.yaml"
DEFAULT_TAGS = ROOT / "config/audio/song_tags.yaml"
DEFAULT_YAML = ROOT / "config/audio/song_profiles.yaml"
DEFAULT_JSON = ROOT / "apps/web/public/audio/song_profiles.json"


def build(catalog_path: Path, tags_path: Path, yaml_output: Path, json_output: Path) -> dict[str, Any]:
    catalog = yaml.safe_load(catalog_path.read_text(encoding="utf-8"))
    tags = yaml.safe_load(tags_path.read_text(encoding="utf-8"))
    by_id = {str(song["id"]): song for song in tags["songs"]}
    songs: list[dict[str, Any]] = []
    for source in catalog["songs"]:
        tagged = by_id.get(str(source["id"]))
        if tagged is None:
            raise ValueError(f"missing generated tags for {source['id']}")
        song = deepcopy(source)
        for key in (
            "slug", "file", "sha256", "source_sha256", "prepared_file", "path", "role",
            "tags", "features", "descriptors", "memberships", "instrument_memberships",
            "target", "vector", "override",
        ):
            if key in tagged:
                song[key] = deepcopy(tagged[key])
        songs.append(song)
    result = {
        "schema_version": "fga16-radio-song-profile-v2",
        "analysis": {
            "classifier_version": "fga-radio-tagger-v1",
            "method": "canonical song catalogue plus deterministic descriptors and declarative memberships",
            "source_catalog": "config/audio/song_catalog.yaml",
            "catalog_version": catalog.get("catalog_version", "unknown"),
        },
        "songs": songs,
    }
    yaml_output.parent.mkdir(parents=True, exist_ok=True)
    json_output.parent.mkdir(parents=True, exist_ok=True)
    yaml_output.write_text(yaml.safe_dump(result, sort_keys=False, allow_unicode=True), encoding="utf-8")
    json_output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    parser.add_argument("--tags", type=Path, default=DEFAULT_TAGS)
    parser.add_argument("--yaml-output", type=Path, default=DEFAULT_YAML)
    parser.add_argument("--json-output", type=Path, default=DEFAULT_JSON)
    args = parser.parse_args()
    result = build(args.catalog, args.tags, args.yaml_output, args.json_output)
    print(f"profile projection: {len(result['songs'])} songs")


if __name__ == "__main__":
    main()
