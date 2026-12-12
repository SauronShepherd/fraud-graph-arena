from __future__ import annotations

import json
import re
from functools import lru_cache
from typing import Any

from fraud_graph_arena.case_packages import CasePackage, CasePackageRegistry
from fraud_graph_arena.narrative.comic import load_comic_script, sequence_comic_metadata
from fraud_graph_arena.narrative.domain import ComicKind, ComicPage, ComicSequence
from fraud_graph_arena.paths import project_root


_COMIC_SHEET_PREFIX = re.compile(r"^([APTS][0-9]+)")


@lru_cache(maxsize=1)
def _comic_sheet_manifest() -> dict[str, Any]:
    path = project_root() / "apps" / "web" / "src" / "narrative" / "comic-sheet-manifest.json"
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected a JSON object")
    return value


def _canonical_comic_asset(panel_id: str, kind: ComicKind, index: int, fallback: str) -> str:
    """Return the configured comic sheet for every published playable vignette."""

    match = _COMIC_SHEET_PREFIX.match(panel_id)
    if not match:
        return fallback
    side = "OPEN" if kind == ComicKind.OPENING else "CLOSE"
    manifest = _comic_sheet_manifest()
    sheets = manifest.get("sheets", {})
    frame_count = int(manifest.get("frame_count_per_sheet", 6))
    candidates = sorted(
        (str(sheet_id) for sheet_id in sheets if str(sheet_id).startswith(f"{match.group(1)}_{side}_")),
        key=lambda sheet_id: int(sheet_id.rsplit("_", 1)[-1]),
    )
    sheet_index = index // frame_count
    if sheet_index >= len(candidates):
        return fallback
    asset = sheets[candidates[sheet_index]].get("asset")
    return str(asset) if asset else fallback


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


def _scripted_pages(
    package: CasePackage,
    scope: dict[str, Any],
    *,
    kind: ComicKind,
    variant: str | None = None,
    comic_script: dict[str, Any] | None = None,
) -> tuple[ComicPage, ...]:
    """Project the canonical case-authored comic script into API pages."""

    if comic_script:
        sequence = comic_script["sequences"][kind.value.lower()]
        if kind == ComicKind.CLOSING:
            sequence = sequence["variants"][str(variant or "EXCELLENT").upper()]
        scripted_pages: list[ComicPage] = []
        for index, panel in enumerate(sequence["panels"]):
            caption = str(panel["caption"])
            canonical_asset = _canonical_comic_asset(str(panel["id"]), kind, index, str(panel["image_url"]))
            scripted_pages.append(
                ComicPage(
                    id=str(panel["id"]),
                    position=int(panel["position"]),
                    title=f"Panel {int(panel['position']):02d}",
                    narration=caption,
                    image_url=canonical_asset,
                    alt_text=str(panel.get("alt_text") or f"Comic panel {panel['position']} for {package.title}"),
                    caption=caption,
                    transcript=str(panel.get("transcript") or " ".join(f"{bubble['speaker']}: {bubble['text']}" for bubble in panel["bubbles"])),
                    audio_asset_id=None,
                    timeline={**panel, "image_url": canonical_asset},
                )
            )
        return tuple(scripted_pages)

    return _pages(package, scope)


def _from_manifest(package: CasePackage) -> tuple[ComicSequence, ComicSequence]:
    manifest = package.narrative
    opening = manifest["opening"]
    closing = manifest["closing"]
    manifest_audio_ids = tuple(str(item["id"]) for item in manifest["audio"]["assets"] if item.get("enabled"))
    comic_script = load_comic_script(package.package_dir, package.case_id)
    opening_sequence = ComicSequence(
        id=str(opening["sequence_id"]),
        case_id=package.case_id,
        case_version=package.case_version,
        kind=ComicKind.OPENING,
        skippable=bool(opening["skippable"]),
        pages=_scripted_pages(package, opening, kind=ComicKind.OPENING, comic_script=comic_script),
        fictionalization_statement=str(manifest["fictionalization_statement"]),
        reduced_motion_behavior=str(opening["reduced_motion_behavior"]),
        preload_next=bool(opening["preload_next"]),
        audio_asset_ids=manifest_audio_ids,
        comic=sequence_comic_metadata(comic_script),
    )
    variants = {
        str(name).upper(): _scripted_pages(
            package,
            scope,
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
        pages=_scripted_pages(package, closing, kind=ComicKind.CLOSING, variant="EXCELLENT", comic_script=comic_script),
        variants=variants,
        fictionalization_statement=str(manifest["fictionalization_statement"]),
        reduced_motion_behavior=str(closing["reduced_motion_behavior"]),
        preload_next=bool(closing["preload_next"]),
        audio_asset_ids=manifest_audio_ids,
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
