"""Validate complete FGA-16 comic coverage, scripts and shipped panel assets."""

from __future__ import annotations

import json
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
EXPECTED_PANEL_OCCURRENCES = EXPECTED_CASES * (OPENING_PANELS + CLOSING_PANELS * len(CLOSURE_VARIANTS))


def validate_inventory(root: Path | None = None) -> dict[str, Any]:
    root = root or project_root()
    registry = CasePackageRegistry()
    packages = registry.published()
    errors: list[str] = []
    panel_ids: set[str] = set()
    referenced_assets: set[Path] = set()
    opening_signatures: set[str] = set()
    case_reports: list[dict[str, Any]] = []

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
        if len(opening) != OPENING_PANELS:
            errors.append(f"{package.case_id}: expected {OPENING_PANELS} opening panels, found {len(opening)}")
        for variant in CLOSURE_VARIANTS:
            if variant not in variants:
                errors.append(f"{package.case_id}: missing closing variant {variant}")
                continue
            if len(variants[variant]["panels"]) != CLOSING_PANELS:
                errors.append(f"{package.case_id}: {variant} expected {CLOSING_PANELS} panels, found {len(variants[variant]['panels'])}")

        first_text = str(opening[0]["bubbles"][0]["text"]) if opening else ""
        if first_text in opening_signatures:
            errors.append(f"{package.case_id}: opening script is duplicated across cases")
        opening_signatures.add(first_text)
        if package.case_id not in json.dumps(script):
            errors.append(f"{package.case_id}: script does not identify its case in its authored content")

        occurrences = 0
        for sequence in [opening, *[variants.get(variant, {"panels": []})["panels"] for variant in CLOSURE_VARIANTS]]:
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
                if len(panel.get("bubbles", [])) < 2:
                    errors.append(f"{package.case_id}: panel {panel_id} needs detective and partner dialogue")
                if len({str(bubble["text"]) for bubble in panel.get("bubbles", [])}) != len(panel.get("bubbles", [])):
                    errors.append(f"{package.case_id}: panel {panel_id} repeats a dialogue bubble")
        case_reports.append({"case_id": package.case_id, "opening": len(opening), "closing_variants": {name: len(variants.get(name, {}).get("panels", [])) for name in CLOSURE_VARIANTS}, "panels": occurrences})

    asset_root = root / "apps" / "web" / "public" / "assets" / "legacy" / "cases" / "fga16"
    # The directory also contains the older FGA15/FGA20 aliases (OPEN/CLOSE)
    # used by the legacy media registry.  FGA16 owns the explicit OPENING and
    # CLOSING namespace, so only those files belong to this inventory.
    shipped_assets = (
        {path for path in asset_root.glob("*.png") if "_OPENING_" in path.name or "_CLOSING_" in path.name}
        if asset_root.is_dir()
        else set()
    )
    stale_assets = shipped_assets - referenced_assets
    missing_assets = referenced_assets - shipped_assets
    if missing_assets:
        errors.extend(f"asset not shipped: {path.name}" for path in sorted(missing_assets))
    if stale_assets:
        errors.extend(f"stale unreferenced asset: {path.name}" for path in sorted(stale_assets))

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
        "case_reports": case_reports,
        "errors": errors,
    }


def main() -> int:
    result = validate_inventory()
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
