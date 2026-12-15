"""Validate the authoritative per-case comic-sheet crop manifest."""

from __future__ import annotations

import json
import hashlib
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fraud_graph_arena.case_packages import CasePackageRegistry


MANIFEST_PATH = ROOT / "apps" / "web" / "src" / "narrative" / "comic-sheet-manifest.json"
SHEET_PREFIX = re.compile(r"^([APTS]\d+)_(OPEN|CLOSE)_(\d+)$")


def validate_manifest(root: Path = ROOT) -> dict[str, Any]:
    errors: list[str] = []
    if not MANIFEST_PATH.is_file():
        return {"status": "FAIL", "sheets": 0, "cases": 0, "errors": [f"missing {MANIFEST_PATH}"]}
    value = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if value.get("schema_version") != "fga-comic-sheet-crops-v1":
        errors.append("schema_version must be fga-comic-sheet-crops-v1")
    frame_count = value.get("frame_count_per_sheet")
    if frame_count != 6:
        errors.append(f"frame_count_per_sheet must be 6, found {frame_count!r}")
    sheets = value.get("sheets", {})
    cases = value.get("cases", {})
    if not isinstance(sheets, dict) or not sheets:
        errors.append("sheets must be a non-empty object")
        sheets = {}
    if not isinstance(cases, dict) or not cases:
        errors.append("cases must be a non-empty object")
        cases = {}

    for sheet_id, sheet in sheets.items():
        match = SHEET_PREFIX.fullmatch(str(sheet_id))
        if not match:
            errors.append(f"invalid sheet id: {sheet_id}")
        if not isinstance(sheet, dict):
            errors.append(f"{sheet_id}: sheet must be an object")
            continue
        expected_kind = "OPENING" if match and match.group(2) == "OPEN" else "CLOSING"
        if sheet.get("kind") != expected_kind:
            errors.append(f"{sheet_id}: kind must be {expected_kind}")
        asset = str(sheet.get("asset", ""))
        if not asset.startswith("/assets/comics/"):
            errors.append(f"{sheet_id}: asset must be under /assets/comics")
        elif not (root / "apps" / "web" / "public" / asset.lstrip("/")).is_file():
            errors.append(f"{sheet_id}: missing asset {asset}")
        panels = sheet.get("panels")
        if not isinstance(panels, list) or len(panels) != frame_count:
            errors.append(f"{sheet_id}: expected {frame_count} panel coordinates")
            continue
        positions = []
        for expected_position, panel in enumerate(panels, start=1):
            if not isinstance(panel, dict):
                errors.append(f"{sheet_id} panel {expected_position}: expected object")
                continue
            positions.append(panel.get("position"))
            if panel.get("position") != expected_position:
                errors.append(f"{sheet_id}: panel positions must be row-major 1..{frame_count}")
            top_left = panel.get("top_left", {})
            bottom_right = panel.get("bottom_right", {})
            try:
                x0, y0 = float(top_left["x"]), float(top_left["y"])
                x1, y1 = float(bottom_right["x"]), float(bottom_right["y"])
            except (KeyError, TypeError, ValueError):
                errors.append(f"{sheet_id} panel {expected_position}: missing top_left/bottom_right coordinates")
                continue
            if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
                errors.append(f"{sheet_id} panel {expected_position}: invalid normalized rectangle")

    registry = CasePackageRegistry()
    published = registry.published()
    for package in published:
        binding = cases.get(package.case_id)
        if not isinstance(binding, dict):
            errors.append(f"{package.case_id}: missing case binding")
            continue
        if binding.get("path_id") != package.path_id:
            errors.append(f"{package.case_id}: path_id does not match package")
        for key, expected_kind in (("opening_sheets", "OPENING"), ("closing_sheets", "CLOSING")):
            ids = binding.get(key)
            if not isinstance(ids, list) or not ids:
                errors.append(f"{package.case_id}: {key} must be a non-empty list")
                continue
            for sheet_id in ids:
                sheet = sheets.get(sheet_id)
                if not isinstance(sheet, dict):
                    errors.append(f"{package.case_id}: {key} references missing {sheet_id}")
                elif sheet.get("case_id") != package.case_id or sheet.get("kind") != expected_kind:
                    errors.append(f"{package.case_id}: {sheet_id} binding metadata mismatch")

    generated_reference_assets = sorted(
        {
            root / "apps" / "web" / "public" / str(sheet.get("asset", "")).lstrip("/")
            for sheet in sheets.values()
            if isinstance(sheet, dict) and sheet.get("source") == "generated-sepia-reference-grade"
        }
    )
    generated_hashes: dict[str, list[str]] = {}
    for asset in generated_reference_assets:
        if asset.is_file():
            digest = hashlib.sha256(asset.read_bytes()).hexdigest()
            generated_hashes.setdefault(digest, []).append(asset.name)
    duplicate_generated_reference_assets = {
        digest: names for digest, names in generated_hashes.items() if len(names) > 1
    }
    if len(generated_reference_assets) != 16:
        errors.append(
            f"expected 16 generated sepia reference sheets, found {len(generated_reference_assets)}"
        )
    if duplicate_generated_reference_assets:
        errors.append("generated sepia reference sheets must not reuse identical binary assets")

    return {
        "status": "PASS" if not errors else "FAIL",
        "manifest": str(MANIFEST_PATH.relative_to(root)),
        "cases": len(cases),
        "published_cases": len(published),
        "sheets": len(sheets),
        "frames": sum(len(sheet.get("panels", [])) for sheet in sheets.values() if isinstance(sheet, dict)),
        "generated_reference_sheets": len(generated_reference_assets),
        "unique_generated_reference_sheets": len(generated_hashes),
        "duplicate_generated_reference_assets": duplicate_generated_reference_assets,
        "errors": sorted(set(errors)),
    }


def main() -> int:
    result = validate_manifest()
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
