from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from fraud_graph_arena.case_packages import CasePackage, CasePackageRegistry
from fraud_graph_arena.narrative.comic import load_comic_script, panel_timeline, sequence_comic_metadata
from fraud_graph_arena.narrative.domain import ComicKind, ComicPage, ComicSequence
from fraud_graph_arena.paths import project_root


@lru_cache(maxsize=1)
def _legacy_media() -> dict[str, Any]:
    """Load the reviewed historical media registry without making it authoritative truth."""

    path = project_root() / "config" / "narrative" / "legacy-media.v2.json"
    if not path.is_file():
        return {}
    value = json.loads(path.read_text(encoding="utf-8"))
    return value if isinstance(value, dict) else {}


def _legacy_case(case_id: str) -> dict[str, Any]:
    cases = _legacy_media().get("cases", {})
    value = cases.get(case_id, {}) if isinstance(cases, dict) else {}
    return value if isinstance(value, dict) else {}


def _page(package: CasePackage, raw: dict[str, Any]) -> ComicPage:
    asset_ref = str(raw["asset_ref"])
    asset_path = package.assets.get(asset_ref)
    if not asset_path:
        raise ValueError(f"{package.case_id} narrative asset reference is not declared: {asset_ref}")
    caption = str(raw["caption"])
    return ComicPage(
        id=str(raw["id"]),
        position=int(raw["position"]),
        title=str(raw["title"]),
        narration=caption,
        image_url=f"/assets/{asset_path}",
        alt_text=str(raw["alt_text"]),
        caption=caption,
        transcript=str(raw["transcript"]),
        audio_asset_id=raw.get("audio_asset_id"),
    )


def _pages(package: CasePackage, scope: dict[str, Any]) -> tuple[ComicPage, ...]:
    return tuple(_page(package, item) for item in scope["panels"])


def _legacy_pages(
    package: CasePackage,
    scope: dict[str, Any],
    specs: Any,
    *,
    kind: ComicKind,
    variant: str | None = None,
    comic_script: dict[str, Any] | None = None,
) -> tuple[ComicPage, ...]:
    """Project reviewed legacy visuals while retaining the package's spoiler-safe text contract."""

    if comic_script:
        sequence = comic_script["sequences"][kind.value.lower()]
        if kind == ComicKind.CLOSING:
            sequence = sequence["variants"][str(variant or "EXCELLENT").upper()]
        scripted_pages: list[ComicPage] = []
        for panel in sequence["panels"]:
            caption = str(panel["caption"])
            scripted_pages.append(
                ComicPage(
                    id=str(panel["id"]),
                    position=int(panel["position"]),
                    title=f"Panel {int(panel['position']):02d}",
                    narration=caption,
                    image_url=str(panel["image_url"]),
                    alt_text=str(panel.get("alt_text") or f"Noir comic panel {panel['position']} for {package.title}: {caption}"),
                    caption=caption,
                    transcript=str(panel.get("transcript") or " ".join(f"{bubble['speaker']}: {bubble['text']}" for bubble in panel["bubbles"])),
                    audio_asset_id=None,
                    timeline=panel,
                )
            )
        return tuple(scripted_pages)

    if not isinstance(specs, list) or not specs:
        return _pages(package, scope)
    panels = scope.get("panels", [])
    if not isinstance(panels, list) or not panels:
        return _pages(package, scope)
    pages: list[ComicPage] = []
    for index, spec in enumerate(specs, start=1):
        if not isinstance(spec, dict) or not str(spec.get("asset", "")).strip():
            return _pages(package, scope)
        raw = panels[min(index - 1, len(panels) - 1)]
        caption = str(spec.get("caption") or raw["caption"])
        page_variant = variant or "BASE"
        page_id = str(spec.get("id") or f"{package.case_id}_{kind.value}_{page_variant}_{index:02d}_LEGACY")
        pages.append(
            ComicPage(
                id=page_id,
                position=index,
                title=str(spec.get("title") or raw["title"]),
                narration=caption,
                image_url=f"/assets/{str(spec['asset']).lstrip('/')}",
                alt_text=str(spec.get("alt_text") or raw["alt_text"]),
                caption=caption,
                transcript=str(spec.get("transcript") or caption),
                audio_asset_id=spec.get("audio_asset_id") or raw.get("audio_asset_id"),
                timeline=panel_timeline(comic_script, kind=kind.value, position=index, variant=variant),
            )
        )
    return tuple(pages)


def _from_manifest(package: CasePackage) -> tuple[ComicSequence, ComicSequence]:
    manifest = package.narrative
    opening = manifest["opening"]
    closing = manifest["closing"]
    legacy = _legacy_case(package.case_id)
    manifest_audio_ids = tuple(str(item["id"]) for item in manifest["audio"]["assets"] if item.get("enabled"))
    opening_audio_ids = tuple(str(item) for item in legacy.get("opening_audio", manifest_audio_ids))
    closing_audio_ids = tuple(str(item) for item in legacy.get("closing_audio", manifest_audio_ids))
    legacy_opening = legacy.get("opening")
    legacy_closing = legacy.get("closing", {})
    legacy_closing = legacy_closing if isinstance(legacy_closing, dict) else {}
    comic_script = load_comic_script(package.package_dir, package.case_id)
    opening_sequence = ComicSequence(
        id=str(opening["sequence_id"]),
        case_id=package.case_id,
        case_version=package.case_version,
        kind=ComicKind.OPENING,
        skippable=bool(opening["skippable"]),
        pages=_legacy_pages(package, opening, legacy_opening, kind=ComicKind.OPENING, comic_script=comic_script),
        fictionalization_statement=str(manifest["fictionalization_statement"]),
        reduced_motion_behavior=str(opening["reduced_motion_behavior"]),
        preload_next=bool(opening["preload_next"]),
        audio_asset_ids=opening_audio_ids,
        comic=sequence_comic_metadata(comic_script),
    )
    variants = {
        str(name).upper(): _legacy_pages(
            package,
            scope,
            legacy_closing.get(str(name).upper()),
            kind=ComicKind.CLOSING,
            variant=str(name).upper(),
            comic_script=comic_script,
        )
        for name, scope in closing["variants"].items()
    }
    closing_sequence = ComicSequence(
        id=str(closing["sequence_id"]),
        case_id=package.case_id,
        case_version=package.case_version,
        kind=ComicKind.CLOSING,
        skippable=bool(closing["skippable"]),
        pages=_legacy_pages(package, closing, legacy_closing.get("EXCELLENT"), kind=ComicKind.CLOSING, variant="EXCELLENT", comic_script=comic_script),
        variants=variants,
        fictionalization_statement=str(manifest["fictionalization_statement"]),
        reduced_motion_behavior=str(closing["reduced_motion_behavior"]),
        preload_next=bool(closing["preload_next"]),
        audio_asset_ids=closing_audio_ids,
        comic=sequence_comic_metadata(comic_script),
    )
    return opening_sequence, closing_sequence


def _fallback(package: CasePackage) -> tuple[ComicSequence, ComicSequence]:
    """Keep older local packages playable while they migrate to FGA-15 metadata."""

    opening = ComicSequence(
        id=package.briefing["opening_sequence_id"],
        case_id=package.case_id,
        case_version=package.case_version,
        kind=ComicKind.OPENING,
        skippable=True,
        pages=(ComicPage(
            id=f"{package.case_id}_OPENING_01",
            position=1,
            title=package.title,
            narration=package.description,
            image_url=f"/assets/{package.assets['cover']}",
            alt_text=f"Opening case-package illustration for {package.title}.",
        ),),
    )
    closing = ComicSequence(
        id=package.briefing["closing_sequence_id"],
        case_id=package.case_id,
        case_version=package.case_version,
        kind=ComicKind.CLOSING,
        skippable=True,
        pages=(ComicPage(
            id=f"{package.case_id}_CLOSING_01",
            position=1,
            title="Case Receipt",
            narration="The package records the published evidence, the player decision and the versioned result.",
            image_url=f"/assets/{package.assets['infographic']}",
            alt_text=f"Closing case-package illustration for {package.title}.",
        ),),
    )
    return opening, closing


class InMemoryNarrativeRepository:
    """Load spoiler-safe narrative sequences from declarative case packages."""

    def __init__(self, package_registry: CasePackageRegistry | None = None) -> None:
        registry = package_registry or CasePackageRegistry()
        sequences: list[ComicSequence] = []
        for package in registry.all():
            if package.narrative:
                sequences.extend(_from_manifest(package))
            else:
                sequences.extend(_fallback(package))
        self._sequences = tuple(sequences)

    def get_sequence(
        self,
        *,
        case_id: str,
        case_version: str,
        kind: ComicKind,
    ) -> ComicSequence | None:
        normalized_case_id = case_id.strip().upper()
        return next(
            (
                item
                for item in self._sequences
                if item.case_id == normalized_case_id
                and item.case_version == case_version
                and item.kind == kind
            ),
            None,
        )
