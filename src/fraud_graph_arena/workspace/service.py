from __future__ import annotations

from dataclasses import dataclass

from fraud_graph_arena.catalogue import CaseSummary, CatalogueService
from fraud_graph_arena.rounds.domain import DEFAULT_TIME_REMAINING_SECONDS, Round, RoundStatus
from fraud_graph_arena.rounds.service import RoundService
from fraud_graph_arena.shared.errors import ConflictError

SEMANTIC_ACTIONS: tuple[tuple[str, str], ...] = (
    ("COMPARE_IDENTITIES", "Identity comparison is not available for this case."),
    ("FIND_SHARED_FIELDS", "Exact shared-field analysis is not available in Academy yet."),
    ("SEARCH_EVIDENCE", "Evidence search will unlock when the case publishes evidence."),
    ("OPEN_CASE_FILE", "Case-file construction is not available in the empty Academy round."),
)
MANUAL_HYPOTHESIS_ACTION = ("CREATE_HYPOTHESIS", "Record a typed player hypothesis without changing evidence visibility.")
ENTITY_RESOLUTION_ACTION = ("COMPARE_IDENTITIES", "Compare normalized identity fields and review candidates without exposing ground truth.")
GRAPH_ANALYTICS_ACTION = ("RUN_GRAPH_ANALYSIS", "Run a bounded graph action and inspect its supporting relationships without treating structure as guilt.")
NOT_IMPLEMENTED = "NOT_IMPLEMENTED"

@dataclass(frozen=True, slots=True)
class WorkspaceProjection:
    round: Round
    case: CaseSummary
    path_name: str
    empty_state_code: str
    evidence_count: int
    suspect_count: int
    actions: tuple[dict[str, str], ...]
    action_costs: dict[str, int]
    claim_options: tuple[dict[str, str | bool], ...]
    submission_available: bool
    coins_start: int
    time_start_seconds: int
    graph: dict


def _claim_options(package: "CasePackage | None") -> tuple[dict[str, str | bool], ...]:
    if package is None or package.kind != "canonical":
        return ()
    claims = package.rows(package.evidence_rules["required_claims_path"])
    requirements = {
        row.get("claim_id", ""): row
        for row in package.rows("truth/evidence_requirements.csv")
        if row.get("claim_id")
    }
    options: list[dict[str, str | bool]] = []
    for row in claims:
        claim_id = row.get("claim_id", "").strip()
        if not claim_id:
            continue
        requirement = requirements.get(claim_id, {})
        # Expose an authored declaration label and category, never the
        # protected target entity or evaluator-only claim columns.
        label = requirement.get("description", "").strip()
        if not label:
            label = f"{row.get('claim_type', 'GENERAL').replace('_', ' ').title()} evidence statement"
        options.append(
            {
                "claim_id": claim_id,
                "label": label,
                "claim_type": row.get("claim_type", "GENERAL").strip() or "GENERAL",
                "required": row.get("required", "").strip().lower() == "true",
            }
        )
    return tuple(options)


def _published_suspect_count(package: "CasePackage | None") -> int:
    """Expose only the authored count, never protected suspect identities."""
    if package is None or package.kind != "canonical":
        return 0
    primary_markers = ("PRIMARY", "PRINCIPAL", "CONTROLLER", "MASTERMIND", "CULPRIT")
    return sum(
        1
        for row in package.rows("truth/entities.csv")
        if any(marker in f"{row.get('expected_classification', '')} {row.get('operational_role', '')}".upper() for marker in primary_markers)
    )

class WorkspaceService:
    def __init__(self, rounds: RoundService, catalogue: CatalogueService, *, graph_provider: object | None = None) -> None:
        self._rounds = rounds
        self._catalogue = catalogue
        self._graph_provider = graph_provider

    def get(self, round_id: str) -> WorkspaceProjection:
        round_ = self._rounds.require(round_id)
        if round_.status == RoundStatus.CREATED:
            raise ConflictError(code="ROUND_NOT_STARTED", title="Investigation has not started", detail=f"Round '{round_id}' has not started.", recovery="Start the investigation before opening the board.")
        if round_.status == RoundStatus.INTRO_PENDING:
            raise ConflictError(code="INTRO_REQUIRED", title="Academy introduction required", detail="Complete or skip the registered opening comic before entering the board.", recovery=f"Open /rounds/{round_id}/intro and finish the Academy briefing.")
        case = self._catalogue.require_case_for_path(raw_path_id=round_.path_id.value, case_id=round_.case_id, case_version=round_.case_version)
        actions = [
            {"id": action, "state": NOT_IMPLEMENTED, "reason_code": "CAPABILITY_NOT_IMPLEMENTED", "reason": reason}
            for action, reason in SEMANTIC_ACTIONS
        ]
        package = self._catalogue.get_package(round_.case_id, round_.case_version)
        if package is not None and package.kind == "canonical":
            actions = []
            if package.supports("COMPARE_IDENTITIES"):
                action, reason = ENTITY_RESOLUTION_ACTION
                actions.append({"id": action, "state": "AVAILABLE", "reason_code": "READY", "reason": reason})
            if package.supports("CREATE_HYPOTHESIS"):
                action, reason = MANUAL_HYPOTHESIS_ACTION
                actions.append({"id": action, "state": "AVAILABLE", "reason_code": "READY", "reason": reason})
            if package.supports("RUN_GRAPH_ANALYSIS"):
                action, reason = GRAPH_ANALYTICS_ACTION
                actions.append({"id": action, "state": "AVAILABLE", "reason_code": "READY", "reason": reason})
        if round_.status == RoundStatus.SUBMITTED:
            actions = [
                {**item, "state": "LOCKED", "reason_code": "ROUND_SUBMITTED", "reason": "The case has been submitted; its receipt is immutable."}
                for item in actions
            ]
        path = next(path for path in self._catalogue.list_paths() if path.id == round_.path_id)
        graph = self._graph_provider(round_id) if self._graph_provider is not None else {"projection_version": "empty", "nodes": (), "edges": (), "node_count": 0, "edge_count": 0}
        action_costs = {}
        if package is not None:
            action_costs = {
                str(action): int(cost)
                for action, cost in package.economy.get("costs", {}).items()
                if action in package.supported_actions
            }
        submission_available = package is not None and package.supports("SUBMIT")
        return WorkspaceProjection(
            round_,
            case,
            path.name,
            "GRAPH_READY" if graph["nodes"] else "NO_EVIDENCE_REVEALED",
            len(graph["nodes"]),
            _published_suspect_count(package),
            tuple(actions),
            action_costs,
            _claim_options(package),
            submission_available,
            int(package.initial_credits) if package is not None else int(round_.credits_remaining),
            DEFAULT_TIME_REMAINING_SECONDS,
            graph,
        )
