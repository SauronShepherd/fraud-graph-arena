from __future__ import annotations

import json

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.narrative import ComicKind
from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository
from fraud_graph_arena.paths import project_root


def _media() -> dict:
    return json.loads((project_root() / "config/narrative/media-manifest.v3.json").read_text(encoding="utf-8"))


def test_selection_and_radio_assets_are_shipped() -> None:
    media = _media()
    assets_root = project_root() / "apps/web/public/assets"
    selection = media["selection"]
    paths = [selection["path"], *selection["cases"].values()]
    paths.extend(item["source"] for item in media["audio"].values())
    assert all((assets_root / path).is_file() for path in paths)


def test_canonical_comics_are_the_only_playable_narrative_visual_route() -> None:
    registry = CasePackageRegistry()
    repository = InMemoryNarrativeRepository(registry)
    assets_root = project_root() / "apps/web/public/assets"
    for package in registry.published():
        for kind in (ComicKind.OPENING, ComicKind.CLOSING):
            sequence = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=kind)
            assert sequence is not None
            pages = [*sequence.pages, *(page for variant in sequence.variants.values() for page in variant)]
            assert pages
            for page in pages:
                assert page.image_url.startswith("/assets/comics/")
                assert page.image_url.endswith("_comic.png"), page.image_url
                assert page.timeline is None or str(page.timeline.get("image_url", "")).endswith("_comic.png")
                assert (assets_root / page.image_url.removeprefix("/assets/")).is_file()


def test_case_package_visual_fallbacks_are_canonical_comic_assets() -> None:
    assets_root = project_root() / "apps/web/public/assets"
    for package in CasePackageRegistry().published():
        for asset_name in ("cover", "infographic"):
            asset = package.assets[asset_name]
            assert not asset.startswith("legacy/")
            assert (assets_root / asset).is_file()
