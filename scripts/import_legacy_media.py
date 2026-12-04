"""Import and catalogue the reviewed media from fraud-graph-arena-old.

The old repository is deliberately read-only input.  This importer keeps the
original file names in the generated inventory, normalises whitespace only in
the served URL, and makes the distinction between active narrative panels and
historical branch art explicit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any


CASE_BY_PREFIX = {
    "T1": "ACADEMY_T01",
    "T2": "ACADEMY_T02",
    "T3": "ACADEMY_T03",
    "P1": "MADDOG",
    "P2": "CEO_BARKED_TWICE",
    "P3": "BISCUIT_RELIEF",
    "A1": "BONE_LEDGER",
    "A2": "DOWNLINE",
    "A3": "PHANTOM_VET",
}

CASE_TITLES = {
    "ACADEMY_T01": "The first lesson",
    "ACADEMY_T02": "Connections lab",
    "ACADEMY_T03": "The query desk",
    "MADDOG": "The Maddog Investment Kennel",
    "CEO_BARKED_TWICE": "The CEO Who Barked Twice",
    "BISCUIT_RELIEF": "The Great Biscuit Relief Fund",
    "BONE_LEDGER": "The Bone Ledger",
    "DOWNLINE": "Every Dog Gets a Downline",
    "PHANTOM_VET": "The Phantom Veterinary Clinic",
}

ROLE_LABELS = {
    "comic.opening": "opening comic panel",
    "comic.closing": "closing comic panel",
    "scene.opening": "opening scene",
    "ending.excellent": "excellent ending scene",
    "ending.partial": "partial ending scene",
    "ending.failed": "failed ending scene",
    "branch.budget": "budget-exhaustion branch",
    "branch.red_herring": "red-herring branch",
    "branch.wrong_lead": "wrong-lead branch",
    "debrief": "debrief evidence scene",
    "debrief.cast": "debrief cast scene",
    "debrief.props": "debrief props scene",
    "scene.environment": "environment scene",
    "catalogue.cover": "case cover",
    "shared.login": "legacy login screen",
    "shared.board": "legacy board scene",
    "shared.prop": "shared case-folder prop",
    "shared.environment": "shared environment scene",
}


def safe_filename(name: str) -> str:
    path = Path(name)
    stem = re.sub(r"\s+", "_", path.stem.strip())
    stem = re.sub(r"[^A-Za-z0-9._-]", "_", stem)
    suffix = path.suffix.lower()
    return f"{stem}{suffix}"


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def case_for_image(name: str) -> str | None:
    upper = name.upper().strip()
    for prefix in sorted(CASE_BY_PREFIX, key=len, reverse=True):
        if re.match(rf"^{re.escape(prefix)}(?:[-_]|$)", upper):
            return CASE_BY_PREFIX[prefix]
    return None


def role_for_image(name: str) -> str:
    token = name.upper().replace(" ", "")
    if "DEBRIEF" in token:
        if "IDENTITY" in token or "MECHANISM" in token or "WARNINGS" in token or "EVIDENCE" in token:
            return "debrief"
    if "CAST" in token:
        return "debrief.cast"
    if "PROPS" in token or token.startswith("PROP-"):
        return "debrief.props" if token[0] != "P" or "PROP-" not in token else "shared.prop"
    if "WRONG-TREE" in token:
        return "branch.wrong_lead"
    if "SQUIRREL" in token:
        return "branch.red_herring"
    if "BUDGET" in token:
        return "branch.budget"
    if "CLEAN" in token:
        return "ending.excellent"
    if "PARTIAL" in token:
        return "ending.partial"
    if "COLD" in token:
        return "ending.failed"
    if re.search(r"(?:^|[-_])OPEN(?:[-_]|\.)", token):
        return "scene.opening" if "-OPEN-" in token else "comic.opening"
    if "CLOSE" in token:
        return "comic.closing"
    if "COVER" in token:
        return "catalogue.cover"
    if "ENV-" in token:
        return "scene.environment"
    if token == "LOGIN.PNG":
        return "shared.login"
    if token == "BOARD.PNG":
        return "shared.board"
    if token == "PROP-CASE-FOLDER.PNG":
        return "shared.prop"
    return "shared.environment"


def audio_purpose(name: str) -> tuple[str, list[str]]:
    upper = name.upper().strip()
    if upper == "SONG-INITIAL-NAVIGATION.MP3":
        return "navigation", []
    if "P1-PRESENTATION" in upper or "P1-CONCLUSION" in upper:
        return "MADDOG soundtrack", ["MADDOG"]
    if "P2-PRESENTATION" in upper or "P2-CONCLUSION" in upper:
        return "CEO Who Barked Twice soundtrack", ["CEO_BARKED_TWICE"]
    return "legacy radio archive", []


def make_panel(
    asset: str,
    case_id: str,
    role: str,
    position: int,
    *,
    variant: str | None = None,
) -> dict[str, Any]:
    title = CASE_TITLES.get(case_id, case_id)
    label = ROLE_LABELS.get(role, "historical scene")
    suffix = f" · {variant.lower()}" if variant else ""
    caption = (
        f"{title}{suffix}: this {label} frames the investigation. "
        "It is a visual cue, not proof; the playable board and its published records remain authoritative."
    )
    return {
        "asset": asset,
        "title": f"{title} — {label}",
        "caption": caption,
        "alt_text": f"Historical Fraud Graph Arena {label} for {title}.",
    }


def normalise_existing_specs(value: Any) -> None:
    if isinstance(value, list):
        for item in value:
            if isinstance(item, dict) and isinstance(item.get("asset"), str):
                item["asset"] = f"legacy/cases/{safe_filename(Path(item['asset']).name)}"
    elif isinstance(value, dict):
        for nested in value.values():
            normalise_existing_specs(nested)


def enrich_cases(base: dict[str, Any], served_names: set[str]) -> None:
    for case_id, case_media in base["cases"].items():
        normalise_existing_specs(case_media)
        prefix = next((key for key, value in CASE_BY_PREFIX.items() if value == case_id), None)
        case_media.setdefault("branches", [])
        if prefix:
            family_names = sorted(
                name for name in served_names if name.upper().startswith(prefix) and name.lower().endswith(".png")
            )
            used_opening = set()
            opening = case_media.get("opening", [])
            if isinstance(opening, list):
                used_opening.update(str(item.get("asset")) for item in opening if isinstance(item, dict))
            closing = case_media.get("closing", {})
            used_closing: dict[str, set[str]] = {}
            if isinstance(closing, dict):
                for variant_name, specs in closing.items():
                    used_closing[str(variant_name)] = set()
                    if isinstance(specs, list):
                        used_closing[str(variant_name)].update(
                            str(item.get("asset")) for item in specs if isinstance(item, dict)
                        )

            rich_open = [name for name in family_names if "-OPEN-" in name.upper()]
            if not rich_open and prefix == "P3":
                rich_open = [name for name in family_names if "-BUDGET-" in name.upper()]
            if isinstance(opening, list):
                for index, name in enumerate(rich_open, start=len(opening) + 1):
                    asset = f"legacy/cases/{name}"
                    if asset not in used_opening:
                        opening.append(make_panel(asset, case_id, role_for_image(name), index))
                        used_opening.add(asset)

            branch_by_variant = {
                "EXCELLENT": "ending.excellent",
                "PARTIAL": "ending.partial",
                "FAILED": "ending.failed",
            }
            if isinstance(closing, dict):
                for variant, role in branch_by_variant.items():
                    specs = closing.get(variant)
                    if not isinstance(specs, list):
                        continue
                    branch_names = [name for name in family_names if role_for_image(name) == role]
                    if not branch_names and variant == "EXCELLENT" and prefix == "P3":
                        branch_names = [name for name in family_names if role_for_image(name) == "ending.partial"]
                    for index, name in enumerate(branch_names, start=len(specs) + 1):
                        asset = f"legacy/cases/{name}"
                        used_for_variant = used_closing.setdefault(variant, set())
                        if asset not in used_for_variant:
                            specs.append(make_panel(asset, case_id, role, index, variant=variant))
                            used_for_variant.add(asset)

            used = used_opening | set().union(*used_closing.values())
            for name in family_names:
                asset = f"legacy/cases/{name}"
                if asset in used:
                    continue
                role = role_for_image(name)
                case_media["branches"].append(
                    {
                        **make_panel(asset, case_id, role, len(case_media["branches"]) + 1),
                        "branch": role,
                    }
                )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()

    source_images = args.source / "images"
    source_audio = args.source / "audios" / "songs"
    if not source_images.is_dir() or not source_audio.is_dir():
        raise SystemExit("source must contain images/ and audios/songs/")

    target_assets = args.root / "apps" / "web" / "public" / "assets" / "legacy"
    target_cases = target_assets / "cases"
    target_selection = target_assets / "selection"
    target_audio_archive = target_assets / "audio" / "archive"
    for directory in (target_cases, target_selection, target_audio_archive):
        directory.mkdir(parents=True, exist_ok=True)

    image_files = sorted(source_images.glob("*.png"), key=lambda path: path.name.lower())
    audio_files = sorted(source_audio.glob("*.mp3"), key=lambda path: path.name.lower())
    if len(image_files) != 174:
        raise SystemExit(f"expected 174 legacy PNG files, found {len(image_files)}")
    if len(audio_files) != 60:
        raise SystemExit(f"expected 60 legacy MP3 files, found {len(audio_files)}")

    copied_images: list[dict[str, Any]] = []
    served_names: set[str] = set()
    for source in image_files:
        target_directory = target_selection if source.name.upper().startswith("SELECT_") else target_cases
        served_name = safe_filename(source.name)
        if served_name in served_names:
            raise SystemExit(f"normalised image name collision: {served_name}")
        served_names.add(served_name)
        target = target_directory / served_name
        shutil.copy2(source, target)
        role = "selection" if target_directory == target_selection else role_for_image(source.name)
        case_id = case_for_image(source.name)
        copied_images.append(
            {
                "source_file": source.name,
                "path": f"legacy/{target_directory.relative_to(target_assets).as_posix()}/{served_name}",
                "case_id": case_id,
                "role": role,
                "bytes": target.stat().st_size,
                "sha256": digest(target),
            }
        )

    copied_audio: list[dict[str, Any]] = []
    audio_names: set[str] = set()
    for source in audio_files:
        served_name = safe_filename(source.name)
        if served_name in audio_names:
            raise SystemExit(f"normalised audio name collision: {served_name}")
        audio_names.add(served_name)
        target = target_audio_archive / served_name
        shutil.copy2(source, target)
        purpose, case_ids = audio_purpose(source.name)
        copied_audio.append(
            {
                "id": f"legacy_audio_{digest(target)[:20]}",
                "source_file": source.name,
                "path": f"legacy/audio/archive/{served_name}",
                "purpose": purpose,
                "case_ids": case_ids,
                "bytes": target.stat().st_size,
                "sha256": digest(target),
                "license_record_id": "fga-jazz-development-fixture",
                "approval_status": "APPROVED_FOR_DEVELOPMENT",
            }
        )

    base_path = args.root / "config" / "narrative" / "legacy-media.v1.json"
    base = json.loads(base_path.read_text(encoding="utf-8"))
    base["schema_version"] = "fga20-legacy-media-v2"
    base["source"]["coverage_note"] = (
        "The complete legacy images/ and audios/songs/ inventory is shipped and hashed. "
        "Active narrative panels use reviewed case-specific material where it exists; "
        "remaining branch, debrief and generic scene art is catalogued explicitly and never "
        "treated as evidence. T4-T12 remain historical catalogue declarations without current "
        "case packages, so they are not silently presented as playable cases."
    )
    base["source"]["source_image_count"] = len(image_files)
    base["source"]["source_audio_count"] = len(audio_files)
    base["source"]["served_image_count"] = len(copied_images)
    base["source"]["served_audio_count"] = len(copied_audio)
    base["source"]["legacy_alias_audio_count"] = len(base.get("audio", {}))
    base["source"]["physical_audio_file_count"] = len(copied_audio) + len(base.get("audio", {}))
    base["source"]["import_policy"] = "COPY_WITH_TRIMMED_WHITESPACE_AND_SHA256_RECEIPT"
    base["visual_library"] = copied_images
    base["audio_archive"] = copied_audio
    base["legacy_planned_cases"] = {
        "DETECTIVE_ACADEMY": {
            "declared_by_old_catalogue": [f"ACADEMY_T{i:02d}" for i in range(1, 13)],
            "playable_current_packages": ["ACADEMY_T01", "ACADEMY_T02", "ACADEMY_T03"],
            "not_migrated_without_case_data": [f"ACADEMY_T{i:02d}" for i in range(4, 13)],
        }
    }
    enrich_cases(base, {item["path"].rsplit("/", 1)[-1] for item in copied_images if item["path"].startswith("legacy/cases/")})

    output = args.root / "config" / "narrative" / "legacy-media.v2.json"
    output.write_text(json.dumps(base, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(
        json.dumps(
            {
                "status": "pass",
                "output": str(output),
                "images": len(copied_images),
                "audio": len(copied_audio),
                "image_bytes": sum(item["bytes"] for item in copied_images),
                "audio_bytes": sum(item["bytes"] for item in copied_audio),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
