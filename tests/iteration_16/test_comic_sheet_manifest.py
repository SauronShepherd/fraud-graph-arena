from __future__ import annotations

from scripts.validate_comic_sheet_manifest import validate_manifest


def test_every_published_case_has_explicit_six_panel_crop_coordinates() -> None:
    report = validate_manifest()

    assert report["status"] == "PASS", report["errors"]
    assert report["cases"] == 14
    assert report["published_cases"] == 14
    assert report["sheets"] == 30
    assert report["frames"] == 180
