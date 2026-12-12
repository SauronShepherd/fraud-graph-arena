from __future__ import annotations

from scripts.validate_comic_sheet_manifest import validate_manifest
from scripts.validate_comic_presentation_manifest import validate_presentation


TEXTLESS_PRESENTATION_CASES = {
    "DOWNLINE",
    "PHANTOM_VET",
    "GOLDEN_HYDRANT",
    "BISCUIT_RELIEF",
    "CRYPTO_KENNEL_LONG_CON",
    "LOVE_LEASHES_OFFSHORE",
    "PANAMA_PAWPERS",
    "ACADEMY_001",
}
PRESENTATION_FRAME_COUNTS = {
    "ACADEMY_001": (4, 3),
    **{case_id: (6, 6) for case_id in TEXTLESS_PRESENTATION_CASES if case_id != "ACADEMY_001"},
}


def test_every_published_case_has_explicit_six_panel_crop_coordinates() -> None:
    report = validate_manifest()

    assert report["status"] == "PASS", report["errors"]
    assert report["cases"] == 14
    assert report["published_cases"] == 14
    assert report["sheets"] == 30
    assert report["frames"] == 180


def test_textless_presentation_manifest_requires_six_short_dialogue_frames() -> None:
    report = validate_presentation()

    assert report["status"] == "PASS", report["errors"]
    assert report["cases"] == len(TEXTLESS_PRESENTATION_CASES)
    assert report["frames_per_side"] == 6
    assert report["max_dialogue_chars"] == 40


def test_textless_runtime_sequences_render_all_frames_with_short_bubbles() -> None:
    import sys

    sys.path.insert(0, "src")
    from fraud_graph_arena.case_packages import CasePackageRegistry
    from fraud_graph_arena.narrative import ComicKind
    from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository

    registry = CasePackageRegistry()
    repository = InMemoryNarrativeRepository(registry)
    for case_id in TEXTLESS_PRESENTATION_CASES:
        package = registry.require(case_id)
        opening = repository.get_sequence(case_id=case_id, case_version=package.case_version, kind=ComicKind.OPENING)
        closing = repository.get_sequence(case_id=case_id, case_version=package.case_version, kind=ComicKind.CLOSING)
        assert opening is not None and closing is not None
        opening_count, closing_count = PRESENTATION_FRAME_COUNTS[case_id]
        assert len(opening.pages) == opening_count
        assert all(page.timeline and page.timeline["embedded_dialogue"] is False for page in opening.pages)
        assert all(len(str(bubble["text"])) <= 40 for page in opening.pages for bubble in page.timeline["bubbles"])
        assert all(len(pages) == closing_count for pages in closing.variants.values())
