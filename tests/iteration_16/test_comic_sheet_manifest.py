from __future__ import annotations

from scripts.validate_comic_sheet_manifest import validate_manifest
from scripts.validate_comic_presentation_manifest import validate_presentation


GENERATED_PRESENTATION_CASES = {
    "DOWNLINE",
    "PHANTOM_VET",
    "GOLDEN_HYDRANT",
    "BISCUIT_RELIEF",
    "CRYPTO_KENNEL_LONG_CON",
    "LOVE_LEASHES_OFFSHORE",
    "PANAMA_PAWPERS",
    "ACADEMY_001",
}
LEGACY_STORY_CASES = {
    "BONE_LEDGER",
    "MADDOG",
    "CEO_BARKED_TWICE",
    "ACADEMY_T01",
    "ACADEMY_T02",
    "ACADEMY_T03",
}
PRESENTATION_FRAME_COUNTS = {
    **{case_id: (3, 3) for case_id in GENERATED_PRESENTATION_CASES},
}


def test_every_published_case_has_explicit_six_panel_crop_coordinates() -> None:
    report = validate_manifest()

    assert report["status"] == "PASS", report["errors"]
    assert report["cases"] == 14
    assert report["published_cases"] == 14
    assert report["sheets"] == 30
    assert report["frames"] == 180
    assert report["generated_reference_sheets"] == 16
    assert report["unique_generated_reference_sheets"] == 16
    assert report["duplicate_generated_reference_assets"] == {}


def test_generated_presentation_manifest_requires_three_short_story_frames() -> None:
    report = validate_presentation()

    assert report["status"] == "PASS", report["errors"]
    assert report["cases"] == len(GENERATED_PRESENTATION_CASES)
    assert report["legacy_cases"] == len(LEGACY_STORY_CASES)
    assert report["total_cases"] == 14
    assert report["frames_per_side"] == 3
    assert report["max_pages_per_sequence"] == 3
    assert report["max_dialogue_chars"] == 34


def test_generated_runtime_sequences_render_all_frames_with_short_bubbles() -> None:
    import sys

    sys.path.insert(0, "src")
    from fraud_graph_arena.case_packages import CasePackageRegistry
    from fraud_graph_arena.narrative import ComicKind
    from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository

    registry = CasePackageRegistry()
    repository = InMemoryNarrativeRepository(registry)
    for case_id in GENERATED_PRESENTATION_CASES:
        package = registry.require(case_id)
        opening = repository.get_sequence(case_id=case_id, case_version=package.case_version, kind=ComicKind.OPENING)
        closing = repository.get_sequence(case_id=case_id, case_version=package.case_version, kind=ComicKind.CLOSING)
        assert opening is not None and closing is not None
        opening_count, closing_count = PRESENTATION_FRAME_COUNTS[case_id]
        assert len(opening.pages) == opening_count
        assert all(page.timeline and page.timeline["embedded_dialogue"] is False for page in opening.pages)
        assert all(len(str(bubble["text"])) <= 34 for page in opening.pages for bubble in page.timeline["bubbles"])
        assert all(page.timeline["sheet_frame"] in {1, 3, 4, 6} for page in opening.pages)
        assert all(len(pages) == closing_count for pages in closing.variants.values())


def test_every_runtime_comic_story_is_limited_to_three_pages() -> None:
    import sys

    sys.path.insert(0, "src")
    from fraud_graph_arena.case_packages import CasePackageRegistry
    from fraud_graph_arena.narrative import ComicKind
    from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository

    registry = CasePackageRegistry()
    repository = InMemoryNarrativeRepository(registry)
    for package in registry.published():
        opening = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=ComicKind.OPENING)
        closing = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=ComicKind.CLOSING)
        assert opening is not None and closing is not None
        assert len(opening.pages) <= 3
        assert all(len(pages) <= 3 for pages in closing.variants.values())
