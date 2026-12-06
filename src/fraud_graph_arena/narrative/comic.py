"""FGA-16 declarative panel-by-panel comic scripts."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from fraud_graph_arena.paths import project_root


COMIC_SCHEMA_VERSION = "fga16-comic-v1"
COMIC_SCHEMA_PATH = "contracts/narrative/fga16-comic.schema.json"


def _schema() -> dict[str, Any]:
    return __import__("json").loads((project_root() / COMIC_SCHEMA_PATH).read_text(encoding="utf-8"))


def _location(error: Any) -> str:
    return ".".join(str(part) for part in error.absolute_path) or "comic"


def validate_comic_script(value: dict[str, Any], *, case_id: str | None = None) -> list[str]:
    errors = [f"{_location(error)}: {error.message}" for error in Draft202012Validator(_schema()).iter_errors(value)]
    if not errors and case_id and value.get("case_id") != case_id:
        errors.append(f"case_id: expected {case_id}")
    return sorted(set(errors))


@lru_cache(maxsize=64)
def load_comic_script(package_dir: Path, case_id: str) -> dict[str, Any] | None:
    path = package_dir / "narrative" / "comic.yaml"
    if not path.is_file():
        return None
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a YAML object")
    errors = validate_comic_script(value, case_id=case_id)
    if errors:
        raise ValueError(f"{path}: invalid FGA-16 comic script: {'; '.join(errors)}")
    return value


def sequence_comic_metadata(script: dict[str, Any] | None) -> dict[str, Any]:
    if not script:
        return {}
    return {
        "version": script["schema_version"],
        "music": script["music"],
        "voice": script["voice"],
        "defaults": script["defaults"],
        "characters": script["characters"],
    }


def panel_timeline(
    script: dict[str, Any] | None,
    *,
    kind: str,
    position: int,
    variant: str | None = None,
) -> dict[str, Any] | None:
    if not script:
        return None
    sequence = script["sequences"][kind.lower()]
    if kind == "CLOSING":
        sequence = sequence["variants"][str(variant or "EXCELLENT").upper()]
    panels = sequence["panels"]
    if not panels:
        return None
    return panels[min(position - 1, len(panels) - 1)]
