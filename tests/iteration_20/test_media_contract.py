from __future__ import annotations

import json

from fraud_graph_arena.case_packages import CasePackageRegistry
from fraud_graph_arena.narrative import ComicKind
from fraud_graph_arena.narrative.adapters.memory import InMemoryNarrativeRepository
from fraud_graph_arena.paths import project_root


def _media() -> dict:
    return json.loads((project_root() / "config/narrative/media-manifest.v3.json").read_text(encoding="utf-8"))


def _comic_sheet_assets() -> set[str]:
    manifest_path = project_root() / "apps/web/src/narrative/comic-sheet-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {sheet["asset"] for sheet in manifest["sheets"].values()}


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
    comic_sheet_assets = _comic_sheet_assets()
    for package in registry.published():
        for kind in (ComicKind.OPENING, ComicKind.CLOSING):
            sequence = repository.get_sequence(case_id=package.case_id, case_version=package.case_version, kind=kind)
            assert sequence is not None
            pages = [*sequence.pages, *(page for variant in sequence.variants.values() for page in variant)]
            assert pages
            for page in pages:
                assert page.image_url.startswith("/assets/comics/")
                assert page.image_url in comic_sheet_assets, page.image_url
                if page.timeline is not None and page.timeline.get("image_url"):
                    assert str(page.timeline["image_url"]) in comic_sheet_assets
                assert (assets_root / page.image_url.removeprefix("/assets/")).is_file()


def test_case_package_visual_fallbacks_are_canonical_comic_assets() -> None:
    assets_root = project_root() / "apps/web/public/assets"
    for package in CasePackageRegistry().published():
        for asset_name in ("cover", "infographic"):
            asset = package.assets[asset_name]
            assert not asset.startswith("legacy/")
            assert (assets_root / asset).is_file()
