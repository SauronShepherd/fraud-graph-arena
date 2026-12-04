from __future__ import annotations

import json

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.narrative import ComicKind
from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository
from fraud_graph_arena.paths import project_root


def _media() -> dict:
    return json.loads((project_root() / "config/narrative/legacy-media.v1.json").read_text(encoding="utf-8"))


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
