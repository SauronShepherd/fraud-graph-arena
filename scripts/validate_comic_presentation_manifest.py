"""Validate textless comic presentation pages and their short dialogue contract."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PRESENTATION_PATH = ROOT / "apps" / "web" / "src" / "narrative" / "comic-presentation-manifest.json"
SHEET_PATH = ROOT / "apps" / "web" / "src" / "narrative" / "comic-sheet-manifest.json"


def validate_presentation(root: Path = ROOT) -> dict[str, Any]:
    errors: list[str] = []
    if not PRESENTATION_PATH.is_file():
        return {"status": "FAIL", "cases": 0, "errors": [f"missing {PRESENTATION_PATH}"]}
    value = json.loads(PRESENTATION_PATH.read_text(encoding="utf-8"))
    frame_count = int(value.get("frame_count", 0))
    max_pages = int(value.get("max_pages_per_sequence", 0))
    max_chars = int(value.get("short_dialogue_max_chars", 0))
    if value.get("schema_version") != "fga-comic-presentation-v1":
        errors.append("schema_version must be fga-comic-presentation-v1")
    if frame_count != 3:
        errors.append(f"frame_count must be 3, found {frame_count}")
    if max_pages != 3:
        errors.append(f"max_pages_per_sequence must be 3, found {max_pages}")
    if max_chars <= 0:
        errors.append("short_dialogue_max_chars must be positive")
    cases = value.get("cases", {})
    if not isinstance(cases, dict) or not cases:
        errors.append("cases must be a non-empty object")
        cases = {}

    sheet_manifest = json.loads(SHEET_PATH.read_text(encoding="utf-8")) if SHEET_PATH.is_file() else {}
    sheets = sheet_manifest.get("sheets", {}) if isinstance(sheet_manifest, dict) else {}
    for case_id, case in cases.items():
        if not isinstance(case, dict):
            errors.append(f"{case_id}: expected an object")
            continue
        for side in ("opening", "closing"):
            frames = case.get(side)
            expected_count = frame_count
            if not isinstance(frames, list) or len(frames) != expected_count:
                errors.append(f"{case_id}.{side}: expected {expected_count} frames")
                continue
            for index, frame in enumerate(frames, start=1):
                if not isinstance(frame, dict):
                    errors.append(f"{case_id}.{side}[{index}]: expected an object")
                    continue
                if not str(frame.get("caption", "")).strip():
                    errors.append(f"{case_id}.{side}[{index}]: missing caption")
                try:
                    sheet_frame = int(frame.get("sheet_frame", index))
                except (TypeError, ValueError):
                    sheet_frame = 0
                if not 1 <= sheet_frame <= 6:
                    errors.append(f"{case_id}.{side}[{index}]: sheet_frame must be between 1 and 6")
                dialogue = frame.get("dialogue")
                if not isinstance(dialogue, list) or len(dialogue) != 2:
                    errors.append(f"{case_id}.{side}[{index}]: expected two short dialogue lines")
                    continue
                for line in dialogue:
                    text = str(line).strip()
                    if not text:
                        errors.append(f"{case_id}.{side}[{index}]: empty dialogue")
                    if len(text) > max_chars:
                        errors.append(f"{case_id}.{side}[{index}]: dialogue exceeds {max_chars} characters")

        prefix = {"DOWNLINE": "A2", "PHANTOM_VET": "A3", "GOLDEN_HYDRANT": "A4", "BISCUIT_RELIEF": "P3", "CRYPTO_KENNEL_LONG_CON": "S1", "LOVE_LEASHES_OFFSHORE": "S2", "PANAMA_PAWPERS": "S3", "ACADEMY_001": "T0"}.get(case_id)
        if prefix:
            for side in ("OPEN", "CLOSE"):
                sheet = sheets.get(f"{prefix}_{side}_1", {})
                if sheet.get("source") != "generated-textless-legacy-grade":
                    errors.append(f"{case_id}: {prefix}_{side}_1 is not a legacy textless sheet")
                if sheet.get("embedded_dialogue") is not False:
                    errors.append(f"{case_id}: {prefix}_{side}_1 must render dialogue as overlay")
                if sheet.get("dialogue_mode") != "short-overlay":
                    errors.append(f"{case_id}: {prefix}_{side}_1 must use short-overlay dialogue mode")
                asset = str(sheet.get("asset", ""))
                if not asset.endswith("_legacy_textless.png"):
                    errors.append(f"{case_id}: {prefix}_{side}_1 must use a legacy textless asset")
                elif not (root / "apps" / "web" / "public" / asset.lstrip("/")).is_file():
                    errors.append(f"{case_id}: missing presentation asset {asset}")

    legacy_cases = value.get("legacy_cases", {})
    if not isinstance(legacy_cases, dict) or not legacy_cases:
        errors.append("legacy_cases must be a non-empty object")
        legacy_cases = {}
    for case_id, case in legacy_cases.items():
        if not isinstance(case, dict):
            errors.append(f"legacy {case_id}: expected an object")
            continue
        for side in ("opening", "closing"):
            frames = case.get(side)
            if not isinstance(frames, list) or len(frames) != max_pages:
                errors.append(f"legacy {case_id}.{side}: expected {max_pages} source frames")
                continue
            kind = "OPENING" if side == "opening" else "CLOSING"
            available_frames = sum(
                6 for sheet in sheets.values()
                if isinstance(sheet, dict) and sheet.get("case_id") == case_id and sheet.get("kind") == kind
            )
            for index, frame in enumerate(frames, start=1):
                try:
                    source_frame = int(frame)
                except (TypeError, ValueError):
                    source_frame = 0
                if not 1 <= source_frame <= available_frames:
                    errors.append(
                        f"legacy {case_id}.{side}[{index}]: source frame must be between 1 and {available_frames}"
                    )

    return {
        "status": "PASS" if not errors else "FAIL",
        "presentation": str(PRESENTATION_PATH.relative_to(root)),
        "cases": len(cases),
        "legacy_cases": len(legacy_cases),
        "total_cases": len(cases) + len(legacy_cases),
        "frames_per_side": frame_count,
        "max_pages_per_sequence": max_pages,
        "max_dialogue_chars": max_chars,
        "errors": sorted(set(errors)),
    }


def main() -> int:
    result = validate_presentation()
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
