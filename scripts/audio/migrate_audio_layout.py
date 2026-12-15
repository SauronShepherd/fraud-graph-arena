"""Relocate and deterministically renumber the FGA audio inventory.

The command writes a SHA-256 manifest before touching files. It is intentionally
small, idempotent and safe to preview with ``--dry-run``. It never decodes or
rewrites MP3 bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).parents[2]
AUDIO_ROOT = ROOT / "apps/web/public/assets/audio"
CATALOG_YAML = ROOT / "config/audio/song_profiles.yaml"
CATALOG_JSON = ROOT / "apps/web/public/audio/song_profiles.json"
MANIFEST = ROOT / "reports/audio-migration/00-audio-manifest.json"

SPECIAL_NAMES = {
    "60-navigation-theme.mp3": "60-navigation-theme.mp3",
    "61-case-open-p1.mp3": "61-case-open-p1.mp3",
    "62-case-close-p1.mp3": "62-case-close-p1.mp3",
    "63-case-open-p2.mp3": "63-case-open-p2.mp3",
    "64-case-close-p2.mp3": "64-case-close-p2.mp3",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git_mv(source: Path, target: Path) -> None:
    subprocess.run(["git", "mv", str(source), str(target)], cwd=ROOT, check=True)


def plan() -> list[dict[str, Any]]:
    catalog = yaml.safe_load(CATALOG_YAML.read_text(encoding="utf-8"))
    entries: list[dict[str, Any]] = []
    for index, song in enumerate(catalog["songs"]):
        old = AUDIO_ROOT / str(song["prepared_file"])
        if not old.is_file():
            raise FileNotFoundError(f"canonical audio file is missing: {old}")
        stem = Path(str(song["prepared_file"])).stem
        slug = stem.split("-", 1)[1] if "-" in stem else stem
        new_name = f"{index:02d}-{slug}.mp3"
        entries.append({"kind": "radio_gameplay", "id": song["id"], "source": str(old.relative_to(ROOT)), "destination": str((AUDIO_ROOT / new_name).relative_to(ROOT)), "sha256": sha256(old), "new_name": new_name})
    for old_name, new_name in SPECIAL_NAMES.items():
        old = AUDIO_ROOT / old_name
        if not old.is_file():
            raise FileNotFoundError(f"canonical special audio file is missing: {old}")
        entries.append({"kind": "special", "id": old_name.removesuffix(".mp3"), "source": str(old.relative_to(ROOT)), "destination": str((AUDIO_ROOT / new_name).relative_to(ROOT)), "sha256": sha256(old), "new_name": new_name})
    return entries


def apply(entries: list[dict[str, Any]]) -> None:
    for entry in entries:
        source = ROOT / entry["source"]
        target = ROOT / entry["destination"]
        if source == target:
            continue
        if target.exists() and sha256(target) != entry["sha256"]:
            raise RuntimeError(f"refusing to overwrite a different file: {target}")
        if source.exists():
            _git_mv(source, target)
    catalog = yaml.safe_load(CATALOG_YAML.read_text(encoding="utf-8"))
    by_id = {entry["id"]: entry for entry in entries if entry["kind"] == "radio_gameplay"}
    for song in catalog["songs"]:
        entry = by_id[song["id"]]
        song["prepared_file"] = entry["new_name"]
        song["path"] = f"/assets/audio/{entry['new_name']}"
        song["role"] = "radio_gameplay"
    catalog["analysis"]["source_directory"] = "apps/web/public/assets/audio"
    catalog["analysis"]["prepared_directory"] = "apps/web/public/assets/audio"
    catalog["analysis"]["catalog_version"] = "fga-radio-catalog-v3"
    CATALOG_YAML.write_text(yaml.safe_dump(catalog, sort_keys=False, allow_unicode=True), encoding="utf-8")
    CATALOG_JSON.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="apply the planned renames and catalog rewrites; required for mutation",
    )
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    args = parser.parse_args()
    if not args.dry_run and not args.apply:
        parser.error("refusing to mutate the audio inventory without --apply")
    entries = plan()
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps({"schema_version": "fga-audio-migration-manifest-v1", "entries": entries}, indent=2) + "\n", encoding="utf-8")
    if args.dry_run:
        print(json.dumps(entries, indent=2))
        return
    apply(entries)
    for entry in entries:
        target = ROOT / entry["destination"]
        if not target.is_file() or sha256(target) != entry["sha256"]:
            raise RuntimeError(f"post-move hash mismatch: {target}")
    print(f"migrated {len(entries)} audio files; manifest={args.manifest}")


if __name__ == "__main__":
    main()
