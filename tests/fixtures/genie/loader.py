from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load_corpus(manifest_path: Path) -> tuple[dict[str, Any], tuple[tuple[str, dict[str, Any]], ...]]:
    """Load the manifest and all declarative prompt groups without prompt knowledge."""
    manifest_path = manifest_path.resolve()
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    groups: list[tuple[str, dict[str, Any]]] = []
    root = manifest_path.parent
    for group in manifest["groups"]:
        group_id = str(group["id"])
        group_path = (root / str(group["file"])).resolve()
        if not group_path.is_relative_to(root):
            raise ValueError(f"prompt group escapes the fixture root: {group_id}")
        payload = yaml.safe_load(group_path.read_text(encoding="utf-8"))
        groups.extend((group_id, case) for case in payload["cases"])
    return manifest, tuple(groups)
