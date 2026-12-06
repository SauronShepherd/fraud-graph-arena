from __future__ import annotations

import json

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.narrative import ComicKind
from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository
from fraud_graph_arena.paths import project_root


def _media() -> dict:
    return json.loads((project_root() / "config/narrative/legacy-media.v2.json").read_text(encoding="utf-8"))


def _specs(value: object) -> list[dict]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, dict)]


def test_legacy_selection_and_audio_assets_are_shipped() -> None:
    media = _media()
    assets_root = project_root() / "apps/web/public/assets"

    selection = media["selection"]
    selection_paths = [selection["path"], *selection["cases"].values()]
    audio_paths = [item["source"] for item in media["audio"].values()]
    for relative_path in [*selection_paths, *audio_paths]:
        assert (assets_root / relative_path).is_file(), relative_path


def test_complete_old_repository_inventory_is_shipped_and_hashed() -> None:
    media = _media()
    assets_root = project_root() / "apps/web/public/assets"

    assert media["source"]["source_image_count"] == 174
    assert media["source"]["source_audio_count"] == 60
    assert media["source"]["served_image_count"] == 174
    assert media["source"]["served_audio_count"] == 60
    assert media["source"]["legacy_alias_audio_count"] == 5
    assert media["source"]["physical_audio_file_count"] == 65

    visual_library = media["visual_library"]
    assert len(visual_library) == 174
    assert len({item["path"] for item in visual_library}) == 174
    for item in visual_library:
        path = assets_root / str(item["path"])
        assert path.is_file(), item["path"]
        assert path.stat().st_size == item["bytes"], item["path"]
        assert item["sha256"] and len(item["sha256"]) == 64

    audio_library = media["audio_archive"]
    assert len(audio_library) == 60
    assert len({item["path"] for item in audio_library}) == 60
    for item in audio_library:
        path = assets_root / str(item["path"])
        assert path.is_file(), item["path"]
        assert path.stat().st_size == item["bytes"], item["path"]
        assert item["sha256"] and len(item["sha256"]) == 64

    alias_paths = [item["source"] for item in media["audio"].values()]
    assert len(alias_paths) == 5
    assert len({str(path) for path in alias_paths}) == 5
    for relative_path in alias_paths:
        assert (assets_root / relative_path).is_file(), relative_path


def test_old_academy_placeholders_are_not_silently_claimed_as_playable() -> None:
    media = _media()
    boundary = media["legacy_planned_cases"]["DETECTIVE_ACADEMY"]
    assert boundary["playable_current_packages"] == ["ACADEMY_T01", "ACADEMY_T02", "ACADEMY_T03"]
    assert boundary["not_migrated_without_case_data"] == [f"ACADEMY_T{i:02d}" for i in range(4, 13)]


def test_each_canonical_case_has_a_reviewed_visual_route_and_audio_fallback() -> None:
    media = _media()
    assets_root = project_root() / "apps/web/public/assets"
    registry = CasePackageRegistry()
    repository = InMemoryNarrativeRepository(registry)

    for case_id, case_media in media["cases"].items():
        package = registry.require(case_id)
        opening = repository.get_sequence(case_id=case_id, case_version=package.case_version, kind=ComicKind.OPENING)
        closing = repository.get_sequence(case_id=case_id, case_version=package.case_version, kind=ComicKind.CLOSING)
        assert opening is not None and closing is not None
        assert opening.audio_asset_ids and closing.audio_asset_ids

        opening_specs = _specs(case_media["opening"])
        closing_specs = [spec for variant in case_media["closing"].values() for spec in _specs(variant)]
        for spec in [*opening_specs, *closing_specs]:
            path = assets_root / str(spec["asset"])
            assert path.is_file(), f"{case_id}: {path}"

        assert all(page.image_url.startswith("/assets/legacy/") for page in opening.pages)
        assert all(page.image_url.startswith("/assets/legacy/") for pages in closing.variants.values() for page in pages)
        assert all(page.alt_text and page.accessible_transcript for page in opening.pages)
        assert all(page.alt_text and page.accessible_transcript for pages in closing.variants.values() for page in pages)


def test_case_package_fallback_assets_match_reviewed_visual_routes() -> None:
    media = _media()
    registry = CasePackageRegistry()

    for case_id, case_media in media["cases"].items():
        package = registry.require(case_id)
        opening = _specs(case_media["opening"])
        excellent = _specs(case_media["closing"].get("EXCELLENT"))
        assert opening and excellent
        assert package.assets["cover"] == opening[0]["asset"]
        assert package.assets["infographic"] == excellent[0]["asset"]


def test_empty_academy_case_uses_shipped_visual_assets() -> None:
    package = CasePackageRegistry().require("ACADEMY_001")
    assets_root = project_root() / "apps/web/public/assets"
    repository = InMemoryNarrativeRepository(CasePackageRegistry())

    opening = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=ComicKind.OPENING)
    closing = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=ComicKind.CLOSING)

    assert opening is not None and closing is not None
    assert len(opening.pages) == 4
    assert len({page.image_url for page in opening.pages}) == 4
    assert all(page.image_url.startswith("/assets/legacy/cases/fga16/") for page in opening.pages)
    assert all(page.image_url.endswith(".png") for page in opening.pages)
    for page in [*opening.pages, *closing.pages]:
        assert page.image_url.startswith("/assets/")
        assert (assets_root / page.image_url.removeprefix("/assets/")).is_file(), page.image_url
