from __future__ import annotations

from fraud_graph_arena.catalogue.domain import CaseSummary, CatalogueSection, PathDefinition
from fraud_graph_arena.narrative.domain import ComicPage, ComicSequence
from fraud_graph_arena.rounds.domain import Round
from fraud_graph_arena.rounds.service import Closing, Opening
from fraud_graph_arena.workspace.service import WorkspaceProjection
from fraud_graph_arena.web.api_models import (
    CaseResponse,
    CatalogueSectionResponse,
    ComicPageResponse,
    ComicSequenceResponse,
    OpeningResponse,
    PathResponse,
    RoundResponse,
    WorkspaceResponse,
)


def map_path(value: PathDefinition) -> PathResponse:
    return PathResponse(
        id=value.id,
        name=value.name,
        description=value.description,
        ranked=value.ranked,
        status=value.status,
        access_message=value.access_message,
    )


def map_case(value: CaseSummary) -> CaseResponse:
    return CaseResponse(
        id=value.id,
        version=value.version,
        path_id=value.path_id,
        name=value.name,
        description=value.description,
        status=value.status,
    )


def _graph_field(value: object, field: str) -> object:
    return value.get(field, "") if isinstance(value, dict) else getattr(value, field)


def map_section(value: CatalogueSection, *, academy_curriculum: dict | None = None) -> CatalogueSectionResponse:
    return CatalogueSectionResponse(
        path=map_path(value.path),
        cases=[map_case(item) for item in value.cases],
        academy_curriculum=academy_curriculum,
    )


def map_round(value: Round) -> RoundResponse:
    return RoundResponse(
        id=value.id,
        player_id=value.player_id,
        path_id=value.path_id,
        case_id=value.case_id,
        case_version=value.case_version,
        status=value.status,
        created_at=value.created_at,
        started_at=value.started_at,
        intro_completed_at=value.intro_completed_at,
        credits_remaining=value.credits_remaining,
        time_remaining_seconds=value.time_remaining_seconds,
        version=value.version,
        submitted_at=value.submitted_at,
        submission_id=value.submission_id,
        release_id=value.release_id,
        package_version=value.package_version,
        rules_version=value.rules_version,
        economy_version=value.economy_version,
        scoring_version=value.scoring_version,
        screen_set_version=value.screen_set_version,
        api_contract_version=value.api_contract_version,
        analytics_version=value.analytics_version,
        package_digest=value.package_digest,
    )


def map_comic_page(value: ComicPage) -> ComicPageResponse:
    return ComicPageResponse(
        id=value.id,
        position=value.position,
        title=value.title,
        narration=value.narration,
        image_url=value.image_url,
        alt_text=value.alt_text,
        caption=value.accessible_caption,
        transcript=value.accessible_transcript,
        audio_asset_id=value.audio_asset_id,
        timeline=value.timeline,
    )


def map_comic_sequence(value: ComicSequence) -> ComicSequenceResponse:
    return ComicSequenceResponse(
        id=value.id,
        case_id=value.case_id,
        case_version=value.case_version,
        kind=value.kind,
        skippable=value.skippable,
        pages=[map_comic_page(item) for item in value.pages],
        variants={name: [map_comic_page(item) for item in pages] for name, pages in value.variants.items()},
        fictionalization_statement=value.fictionalization_statement,
        reduced_motion_behavior=value.reduced_motion_behavior,
        preload_next=value.preload_next,
        audio_asset_ids=list(value.audio_asset_ids),
        comic=value.comic,
    )


def map_opening(value: Opening) -> OpeningResponse:
    return OpeningResponse(
        round=map_round(value.round),
        case=map_case(value.case),
        sequence=map_comic_sequence(value.sequence),
    )


def map_closing(value: Closing) -> OpeningResponse:
    return OpeningResponse(
        round=map_round(value.round),
        case=map_case(value.case),
        sequence=map_comic_sequence(value.sequence),
    )


def map_workspace(value: WorkspaceProjection) -> WorkspaceResponse:
    return WorkspaceResponse(
        round=map_round(value.round), case=map_case(value.case), board_message=f"Published {value.case.name} evidence loaded." if value.graph["node_count"] else "No evidence has been revealed.",
        evidence_count=value.evidence_count, suspect_count=value.suspect_count, path_name=value.path_name,
        empty_state_code=value.empty_state_code, actions=value.actions, action_costs=value.action_costs,
        claim_options=value.claim_options, submission_available=value.submission_available, coins_start=value.coins_start, time_start_seconds=value.time_start_seconds,
        graph={"projection_version": value.graph["projection_version"], "nodes": [{"record_id": _graph_field(node, "record_id"), "record_type": _graph_field(node, "record_type"), "label": _graph_field(node, "label"), "safe_summary": _graph_field(node, "safe_summary"), "record_subtype": _graph_field(node, "record_subtype"), "source_system_id": _graph_field(node, "source_system_id"), "provenance_ref": _graph_field(node, "provenance_ref")} for node in value.graph["nodes"]], "edges": [{"relationship_id": _graph_field(edge, "relationship_id"), "source_record_id": _graph_field(edge, "source_record_id"), "target_record_id": _graph_field(edge, "target_record_id"), "relationship_family": _graph_field(edge, "relationship_family"), "relationship_type": _graph_field(edge, "relationship_type"), "directed": _graph_field(edge, "directed"), "provenance": _graph_field(edge, "provenance"), "player_safe_summary": _graph_field(edge, "player_safe_summary"), "event_time": _graph_field(edge, "event_time")} for edge in value.graph["edges"]], "node_count": value.graph["node_count"], "edge_count": value.graph["edge_count"], "partial": value.graph.get("partial", False), "omitted_node_count": value.graph.get("omitted_node_count", 0), "omitted_edge_count": value.graph.get("omitted_edge_count", 0), "relationship_filters": value.graph.get("relationship_filters", [])},
    )
