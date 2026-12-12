from __future__ import annotations

from pathlib import Path

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.narrative import ComicKind
from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository
from fraud_graph_arena.narrative.comic import load_comic_script, validate_comic_script
from scripts.validate_fga16_comics import GENERIC_LEGACY_TEXT, LEGACY_SHEET_PAGE_COUNTS, validate_inventory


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


def test_fga16_inventory_has_complete_authored_page_sequences() -> None:
    report = validate_inventory()

    assert report["status"] == "PASS", report["errors"]
    assert report["cases"] == 14
    assert report["panel_occurrences"] == 272
    assert report["unique_panel_ids"] == 272
    assert report["referenced_assets"] == 130
    assert report["shipped_assets"] == 160
    assert report["dynamic_comic_sheet_assets"] == 30
    assert report["missing_dynamic_comic_sheet_assets"] == []
    assert report["orphan_assets"] == 0
    assert report["unique_binary_assets"] == 130
    assert report["art_source_counts"] == {"generated-comic-sheet": 104, "legacy-sheet": 168}
    assert all(item["opening"] in {4, 6, 12} for item in report["case_reports"])
    assert all(set(item["closing_variants"]) == {"EXCELLENT", "PARTIAL", "FAILED"} for item in report["case_reports"])
    assert all(set(item["closing_variants"].values()) in ({3}, {6}, {12}) for item in report["case_reports"])


def test_legacy_sheets_are_split_into_independent_vignette_assets_with_transcripts() -> None:
    registry = CasePackageRegistry()
    legacy_sheet_case_ids = {"ACADEMY_T01", "ACADEMY_T02", "ACADEMY_T03", "BONE_LEDGER", "CEO_BARKED_TWICE", "MADDOG"}
    for package in registry.published():
        script = load_comic_script(package.package_dir, package.case_id)
        assert script is not None
        panels = list(script["sequences"]["opening"]["panels"])
        panels.extend(script["sequences"]["closing"]["variants"]["EXCELLENT"]["panels"])
        if package.case_id in legacy_sheet_case_ids:
            assert panels
            assert all(panel["embedded_dialogue"] is True for panel in panels)
            assert all(
                (parts := Path(panel["image_url"]).name.rsplit("_", 2))[-2].isdigit()
                and parts[-1].removesuffix(".png").isdigit()
                for panel in panels
            )
            assert all(panel["alt_text"].strip() and panel["transcript"].strip() for panel in panels)
            assert all(GENERIC_LEGACY_TEXT not in panel["transcript"] for panel in panels)
            assert all(panel["art_source"] == "legacy-sheet" for panel in panels)
        else:
            assert all(panel["embedded_dialogue"] is True for panel in panels)
            assert all(panel["art_source"] == "generated-comic-sheet" for panel in panels)


def test_closing_art_uses_available_branch_variant_or_declares_fallback() -> None:
    expected_variant = {"EXCELLENT": "CLEAN", "PARTIAL": "PARTIAL", "FAILED": "COLD"}
    registry = CasePackageRegistry()
    for package in registry.published():
        script = load_comic_script(package.package_dir, package.case_id)
        assert script is not None
        for variant, panels in script["sequences"]["closing"]["variants"].items():
            for panel in panels["panels"]:
                if panel["art_source"] in {"legacy-sheet", "generated-textless-sheet", "generated-comic-sheet"}:
                    assert panel["art_fallback"] is False
                elif panel["art_source"] == "shared-environment":
                    assert panel["art_fallback"] is True
                elif not panel["art_fallback"]:
                    assert panel["art_variant"] == expected_variant[variant]


def test_all_legacy_vignette_sequences_have_unique_transcripts() -> None:
    registry = CasePackageRegistry()
    for package in registry.published():
        if package.case_id not in LEGACY_SHEET_PAGE_COUNTS:
            continue
        script = load_comic_script(package.package_dir, package.case_id)
        assert script is not None
        sequences = [script["sequences"]["opening"], *script["sequences"]["closing"]["variants"].values()]
        for sequence in sequences:
            transcripts = [panel["transcript"] for panel in sequence["panels"]]
            assert len(transcripts) == len(set(transcripts))


def test_closing_variants_have_distinct_authored_transcripts() -> None:
    """Keep the outcome branches narratively meaningful, not just visually different."""
    registry = CasePackageRegistry()
    for package in registry.published():
        script = load_comic_script(package.package_dir, package.case_id)
        assert script is not None
        transcripts = {
            variant: tuple(panel["transcript"] for panel in sequence["panels"])
            for variant, sequence in script["sequences"]["closing"]["variants"].items()
        }
        assert len(set(transcripts.values())) == len(transcripts), package.case_id
