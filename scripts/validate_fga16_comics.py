"""Validate complete FGA-16 comic coverage, scripts and shipped panel assets."""

from __future__ import annotations

import json
import hashlib
import re
import sys
from pathlib import Path
from typing import Any

# Keep the script runnable directly from a clean checkout, just like the
# repository's pytest configuration does.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.narrative.comic import load_comic_script, validate_comic_script
from fraud_graph_arena.paths import project_root


EXPECTED_CASES = 14
OPENING_PANELS = 4
CLOSING_PANELS = 3
CLOSURE_VARIANTS = ("EXCELLENT", "PARTIAL", "FAILED")
# The six supplied legacy comic sources are 2x3 editorial sheets.  The
# generator splits every sheet into six independent playable vignettes. Other
# FGA-16 packages keep the authored 4+3 page cadence.
LEGACY_SHEET_PAGE_COUNTS = {
    "ACADEMY_T01": (6, 6),
    "ACADEMY_T02": (6, 6),
    "ACADEMY_T03": (6, 6),
    "BONE_LEDGER": (6, 6),
    "CEO_BARKED_TWICE": (6, 6),
    "MADDOG": (12, 12),
}


def expected_counts(case_id: str) -> tuple[int, int]:
    return LEGACY_SHEET_PAGE_COUNTS.get(case_id, (OPENING_PANELS, CLOSING_PANELS))


EXPECTED_PANEL_OCCURRENCES = sum(
    expected_counts(case_id)[0] + expected_counts(case_id)[1] * len(CLOSURE_VARIANTS)
    for case_id in (
        "ACADEMY_001", "ACADEMY_T01", "ACADEMY_T02", "ACADEMY_T03",
        "BONE_LEDGER", "DOWNLINE", "GOLDEN_HYDRANT", "PHANTOM_VET",
        "BISCUIT_RELIEF", "CEO_BARKED_TWICE", "MADDOG",
        "CRYPTO_KENNEL_LONG_CON", "LOVE_LEASHES_OFFSHORE", "PANAMA_PAWPERS",
    )
)

LEGACY_PANEL_FILE = re.compile(r"_(?:\d{2})_(?:\d{2})\.png$")
# Keep the supplied composite pages available as regeneration/compatibility
# sources. Playable panels point to the independent crops instead.
SOURCE_SHEET_ASSETS = {
    "T1_OPEN_1.png", "T1_CLOSE_1.png", "T2_OPEN_1.png", "T2_CLOSE_1.png",
    "T3_OPEN_1.png", "T3_CLOSE_1.png", "A1_OPEN_1.png", "A1_CLOSE_1.png",
    "P1_OPEN_1.png", "P1_OPEN_2.png", "P1_CLOSE_1.png", "P1_CLOSE_2.png",
    "P2_OPEN_1.png", "P2_CLOSE_1.png",
}
COMIC_SHEET_IDS = (
    "A1_OPEN_1", "A1_CLOSE_1", "A2_OPEN_1", "A2_CLOSE_1", "A3_OPEN_1", "A3_CLOSE_1", "A4_OPEN_1", "A4_CLOSE_1",
    "P1_OPEN_1", "P1_CLOSE_1", "P1_OPEN_2", "P1_CLOSE_2", "P2_OPEN_1", "P2_CLOSE_1", "P3_OPEN_1", "P3_CLOSE_1",
    "S1_OPEN_1", "S1_CLOSE_1", "S2_OPEN_1", "S2_CLOSE_1", "S3_OPEN_1", "S3_CLOSE_1",
    "T0_OPEN_1", "T0_CLOSE_1", "T1_OPEN_1", "T1_CLOSE_1", "T2_OPEN_1", "T2_CLOSE_1", "T3_OPEN_1", "T3_CLOSE_1",
)
DYNAMIC_COMIC_SHEET_ASSETS = {f"{sheet_id}_comic.png" for sheet_id in COMIC_SHEET_IDS}
GENERIC_LEGACY_TEXT = "The frame establishes the place and the actors."


def validate_inventory(root: Path | None = None) -> dict[str, Any]:
    root = root or project_root()
    registry = CasePackageRegistry()
    packages = registry.published()
    errors: list[str] = []
    panel_ids: set[str] = set()
    referenced_assets: set[Path] = set()
    opening_signatures: set[str] = set()
    case_reports: list[dict[str, Any]] = []
    art_source_counts: dict[str, int] = {}
    fallback_sequences: set[str] = set()

    if len(packages) != EXPECTED_CASES:
        errors.append(f"expected {EXPECTED_CASES} published packages, found {len(packages)}")

    for package in packages:
        script = load_comic_script(package.package_dir, package.case_id)
        if script is None:
            errors.append(f"{package.case_id}: missing narrative/comic.yaml")
            continue
        errors.extend(f"{package.case_id}: {error}" for error in validate_comic_script(script, case_id=package.case_id))
        opening = script["sequences"]["opening"]["panels"]
        variants = script["sequences"]["closing"]["variants"]
        expected_opening, expected_closing = expected_counts(package.case_id)
        if len(opening) != expected_opening:
            errors.append(f"{package.case_id}: expected {expected_opening} opening panels, found {len(opening)}")
        for variant in CLOSURE_VARIANTS:
            if variant not in variants:
                errors.append(f"{package.case_id}: missing closing variant {variant}")
                continue
            if len(variants[variant]["panels"]) != expected_closing:
                errors.append(f"{package.case_id}: {variant} expected {expected_closing} panels, found {len(variants[variant]['panels'])}")

        first_text = str(opening[0]["bubbles"][0]["text"]) if opening else ""
        if first_text in opening_signatures:
            errors.append(f"{package.case_id}: opening script is duplicated across cases")
        opening_signatures.add(first_text)
        if package.case_id not in json.dumps(script):
            errors.append(f"{package.case_id}: script does not identify its case in its authored content")

        occurrences = 0
        for sequence in [opening, *[variants.get(variant, {"panels": []})["panels"] for variant in CLOSURE_VARIANTS]]:
            transcripts = [str(panel.get("transcript", "")).strip() for panel in sequence]
            if len(transcripts) != len(set(transcripts)):
                errors.append(f"{package.case_id}: sequence repeats a panel transcript")
            for panel in sequence:
                occurrences += 1
                panel_id = str(panel["id"])
                if panel_id in panel_ids:
                    errors.append(f"duplicate panel id: {panel_id}")
                panel_ids.add(panel_id)
                image_url = str(panel["image_url"])
                if not image_url.startswith("/assets/"):
                    errors.append(f"{package.case_id}: invalid image URL {image_url}")
                    continue
                asset_path = root / "apps" / "web" / "public" / image_url.lstrip("/")
                referenced_assets.add(asset_path)
                if not asset_path.is_file():
                    errors.append(f"{package.case_id}: missing panel asset {image_url}")
                for field in ("alt_text", "transcript"):
                    if not str(panel.get(field, "")).strip():
                        errors.append(f"{package.case_id}: panel {panel_id} missing explicit {field}")
                art_source = str(panel.get("art_source", ""))
                art_variant = str(panel.get("art_variant", ""))
                if art_source not in {"legacy-sheet", "generated-comic-sheet", "generated-textless-sheet", "case-specific", "shared-environment"}:
                    errors.append(f"{package.case_id}: panel {panel_id} has invalid art_source")
                if not art_variant:
                    errors.append(f"{package.case_id}: panel {panel_id} missing art_variant")
                art_source_counts[art_source] = art_source_counts.get(art_source, 0) + 1
                if panel.get("art_fallback"):
                    fallback_sequences.add(str(panel_id).rsplit("_", 1)[0])
                if GENERIC_LEGACY_TEXT in " ".join(str(panel.get(field, "")) for field in ("caption", "alt_text", "transcript")):
                    errors.append(f"{package.case_id}: panel {panel_id} still uses generic legacy template text")
                if package.case_id in LEGACY_SHEET_PAGE_COUNTS and not LEGACY_PANEL_FILE.search(asset_path.name):
                    errors.append(f"{package.case_id}: legacy panel is not an independent vignette asset: {asset_path.name}")
                minimum_bubbles = 1 if panel.get("embedded_dialogue") or panel.get("art_source") in {"generated-textless-sheet", "generated-comic-sheet"} else 2
                if len(panel.get("bubbles", [])) < minimum_bubbles:
                    errors.append(f"{package.case_id}: panel {panel_id} needs authored dialogue")
                if len({str(bubble["text"]) for bubble in panel.get("bubbles", [])}) != len(panel.get("bubbles", [])):
                    errors.append(f"{package.case_id}: panel {panel_id} repeats a dialogue bubble")
        case_reports.append({"case_id": package.case_id, "opening": len(opening), "closing_variants": {name: len(variants.get(name, {}).get("panels", [])) for name in CLOSURE_VARIANTS}, "panels": occurrences})

    asset_root = root / "apps" / "web" / "public" / "assets" / "comics"
    # The runtime compositor may select a textless, tone-graded sheet from the
    # authoritative crop manifest even when the authored YAML keeps its
    # semantic fallback image. Count those effective assets as referenced so
    # the inventory covers what the player can actually render.
    sheet_manifest_path = root / "apps" / "web" / "src" / "narrative" / "comic-sheet-manifest.json"
    if sheet_manifest_path.is_file():
        sheet_manifest = json.loads(sheet_manifest_path.read_text(encoding="utf-8"))
        for sheet in sheet_manifest.get("sheets", {}).values():
            if isinstance(sheet, dict) and str(sheet.get("asset", "")).startswith("/assets/"):
                referenced_assets.add(root / "apps" / "web" / "public" / str(sheet["asset"]).lstrip("/"))
    shipped_assets = set(asset_root.glob("*.png")) if asset_root.is_dir() else set()
    dynamic_assets = {asset_root / name for name in DYNAMIC_COMIC_SHEET_ASSETS}
    missing_dynamic_assets = dynamic_assets - shipped_assets
    errors.extend(f"dynamic comic sheet not shipped: {path.name}" for path in sorted(missing_dynamic_assets))
    stale_assets = {
        path for path in shipped_assets - referenced_assets
        if path.name not in SOURCE_SHEET_ASSETS and path not in dynamic_assets
    }
    missing_assets = referenced_assets - shipped_assets
    if missing_assets:
        errors.extend(f"asset not shipped: {path.name}" for path in sorted(missing_assets))
    if stale_assets:
        errors.extend(f"orphan comic asset is not referenced by any package: {path.name}" for path in sorted(stale_assets))

    asset_hashes: set[str] = set()
    for path in sorted(referenced_assets):
        if path.is_file():
            asset_hashes.add(hashlib.sha256(path.read_bytes()).hexdigest())

    actual_occurrences = sum(report["panels"] for report in case_reports)
    if actual_occurrences != EXPECTED_PANEL_OCCURRENCES:
        errors.append(f"expected {EXPECTED_PANEL_OCCURRENCES} panel occurrences, found {actual_occurrences}")

    return {
        "status": "PASS" if not errors else "FAIL",
        "expected_cases": EXPECTED_CASES,
        "cases": len(case_reports),
        "expected_panel_occurrences": EXPECTED_PANEL_OCCURRENCES,
        "panel_occurrences": actual_occurrences,
        "unique_panel_ids": len(panel_ids),
        "referenced_assets": len(referenced_assets),
        "shipped_assets": len(shipped_assets),
        "dynamic_comic_sheet_assets": len(DYNAMIC_COMIC_SHEET_ASSETS),
        "missing_dynamic_comic_sheet_assets": sorted(path.name for path in missing_dynamic_assets),
        "orphan_assets": len(stale_assets),
        "unique_binary_assets": len(asset_hashes),
        "art_source_counts": art_source_counts,
        "fallback_sequences": sorted(fallback_sequences),
        "case_reports": case_reports,
        "errors": errors,
    }


def main() -> int:
    result = validate_inventory()
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
