from __future__ import annotations

from pathlib import Path

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.narrative import ComicKind
from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository
from fraud_graph_arena.narrative.comic import load_comic_script, validate_comic_script
from scripts.validate_fga16_comics import validate_inventory


def test_every_published_case_has_a_valid_fga16_yaml_script() -> None:
    registry = CasePackageRegistry()
    scripts = []
    for package in registry.published():
        script = load_comic_script(package.package_dir, package.case_id)
        assert script is not None
        assert validate_comic_script(script, case_id=package.case_id) == []
        scripts.append(script)
        assert all(panel["image_url"].startswith("/assets/") for panel in script["sequences"]["opening"]["panels"])
        for variant in ("EXCELLENT", "PARTIAL", "FAILED"):
            assert script["sequences"]["closing"]["variants"][variant]["panels"]
    assert len(scripts) == 14


def test_fga16_script_images_are_shipped_and_panel_timeline_reaches_the_api_model() -> None:
    root = Path(__file__).resolve().parents[2]
    registry = CasePackageRegistry()
    repository = InMemoryNarrativeRepository(registry)
    for package in registry.published():
        opening = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=ComicKind.OPENING)
        closing = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=ComicKind.CLOSING)
        assert opening is not None and closing is not None
        assert opening.comic["version"] == "fga16-comic-v1"
        assert opening.pages[0].timeline and opening.pages[0].timeline["bubbles"]
        assert closing.variants["EXCELLENT"][0].timeline
        for page in (*opening.pages, *closing.variants["EXCELLENT"]):
            assert (root / "apps" / "web" / "public" / page.image_url.lstrip("/")).is_file()


def test_fga16_inventory_has_four_opening_and_three_case_specific_closure_panels_per_result() -> None:
    report = validate_inventory()

    assert report["status"] == "PASS", report["errors"]
    assert report["cases"] == 14
    assert report["panel_occurrences"] == 182
    assert report["unique_panel_ids"] == 182
    assert report["referenced_assets"] == 182
    assert report["shipped_assets"] == 182
    assert all(item["opening"] == 4 for item in report["case_reports"])
    assert all(set(item["closing_variants"]) == {"EXCELLENT", "PARTIAL", "FAILED"} for item in report["case_reports"])
    assert all(set(item["closing_variants"].values()) == {3} for item in report["case_reports"])
