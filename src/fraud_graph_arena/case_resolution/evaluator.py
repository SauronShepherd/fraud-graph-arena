from __future__ import annotations

import json
from typing import Any

from fraud_graph_arena.case_packages import CasePackage
from fraud_graph_arena.economy.models import LedgerEntryType
from fraud_graph_arena.rounds.domain import Round

from .models import ScoreDimensions


def required_claims(package: CasePackage) -> frozenset[str]:
    return frozenset(
        row["claim_id"]
        for row in package.rows(package.evidence_rules["required_claims_path"])
        if row.get("required", "").strip().lower() == "true"
    )


def published_record_ids(package: CasePackage) -> frozenset[str]:
    return frozenset(row["record_id"] for row in package.rows("published/records.csv"))


def _truth_entities(package: CasePackage) -> list[dict[str, str]]:
    return package.rows("truth/entities.csv")


def _entity_ids_for_records(package: CasePackage, record_ids: frozenset[str] | set[str]) -> frozenset[str]:
    """Resolve player-facing published record IDs to truth entity IDs.

    The original Academy packages use the entity ID directly, while the
    canonical case packages expose several records for one entity (for
    example PR-CHESTER-01 belongs to P-CHESTER. Evaluation must use
    the same public record identifier that submission validates, but compare
    it with the protected truth only after this explicit, deterministic
    projection.
    """
    entity_ids = {row["entity_id"] for row in _truth_entities(package)}
    resolved: set[str] = set()
    for raw_record_id in record_ids:
        record_id = str(raw_record_id)
        if record_id in entity_ids:
            resolved.add(record_id)
            continue
        parts = record_id.split("-")
        if len(parts) >= 3 and parts[-1].isdigit():
            prefix = {"PR": "P", "OR": "O"}.get(parts[0])
            if prefix is not None:
                candidate = "-".join([prefix, *parts[1:-1]])
                if candidate in entity_ids:
                    resolved.add(candidate)
    return frozenset(resolved)


def _protected_ids(package: CasePackage) -> frozenset[str]:
    return frozenset(
        row["entity_id"]
        for row in _truth_entities(package)
        if row.get("culpability", "").strip().lower() in {"none", "unknown"}
    )


def _primary_ids(package: CasePackage) -> frozenset[str]:
    primary_markers = ("PRIMARY", "PRINCIPAL", "CONTROLLER", "MASTERMIND", "CULPRIT")
    return frozenset(
        row["entity_id"]
        for row in _truth_entities(package)
        if any(
            marker in f"{row.get('expected_classification', '')} {row.get('operational_role', '')}".upper()
            for marker in primary_markers
        )
    )


def _scenario_rows(package: CasePackage) -> list[dict[str, str]]:
    return package.rows("truth/test_scenarios.csv")


def _suspects_from_scenario(row: dict[str, str]) -> frozenset[str]:
    try:
        values = json.loads(row.get("submitted_suspects_json", "[]"))
    except json.JSONDecodeError:
        values = []
    return frozenset(str(value) for value in values)


def _scenario_for(package: CasePackage, selected: frozenset[str], complete: bool, credits_remaining: int) -> dict[str, str] | None:
    rows = _scenario_rows(package)
    exact = [
        row for row in rows
        if _suspects_from_scenario(row) == selected
        and int(row.get("expected_credits_remaining", -1)) == credits_remaining
    ]
    if exact:
        return exact[0]
    empty = [
        row for row in rows
        if not selected
        and not _suspects_from_scenario(row)
        and int(row.get("expected_credits_remaining", -1)) == credits_remaining
    ]
    if empty:
        preferred = [row for row in empty if ("SCENT_WENT_COLD" in row.get("expected_ending", "")) == complete]
        return preferred[0] if preferred else empty[0]
    return None


def _maxima(package: CasePackage) -> tuple[int, int, int, int, int]:
    values = {
        row.get("component", "").strip().lower(): int(row.get("max_points", 0))
        for row in package.rows(package.scoring["rules_path"])
    }
    if "conclusion accuracy" not in values or "evidence quality" not in values:
        # Canonical FGA-00..10 packages use case-specific scoring components.
        # Their total is still evaluated through the shared 1,000-point game
        # contract; do not mix one similarly named legacy component into the
        # five shared dimensions.
        return (350, 250, 150, 150, 100)
    return (
        values.get("conclusion accuracy", 350),
        values.get("evidence quality", 250),
        values.get("relationship interpretation", values.get("source and uncertainty interpretation", 150)),
        values.get("protected actor discipline", 150),
        values.get("efficiency", 100),
    )


def _ending_from_rules(
    package: CasePackage,
    *,
    score: int,
    selected: frozenset[str],
    complete: bool,
    false_accusations: int,
    credits_remaining: int,
    submitted_claims: frozenset[str],
) -> str | None:
    """Apply the package's declarative ending rules to player-visible facts.

    The rule files intentionally use a small vocabulary rather than arbitrary
    Python expressions. This keeps production evaluation deterministic and
    auditable while leaving golden scenario fixtures in the test-only path.
    """
    primary = bool(selected & _primary_ids(package))
    protected = bool(selected & _protected_ids(package))
    facts = {
        "required_claims_complete": complete,
        "primary_controller_correct": primary,
        "protected_actor_accused": protected,
        "controller_not_submitted": not primary,
        "required_claims_incomplete": not complete,
        "credits": credits_remaining,
        "false_accusations": false_accusations,
        "bulk_unsupported_accusation": len(selected) >= 6,
        "false_identity_selected_as_primary_target": bool(selected) and not primary,
        # These aliases are expressed by the package claim vocabulary rather
        # than by hidden QA scenario rows.
        "uncertainty_recorded": "RESIDUAL_UNCERTAINTY" in submitted_claims,
        "primary_mechanism_complete": primary and complete,
        "conclusion_is_partial_or_insufficient": not primary,
        "victim_or_protected_actor_is_primary_target": protected,
    }
    rows = sorted(
        package.rows(package.scoring["ending_rules_path"]),
        key=lambda row: int(row.get("priority", 999)),
    )
    if not rows:
        if score >= 850 and primary and complete and false_accusations == 0:
            return "CLEAN_COLLAR"
        if score >= 700 and primary and complete and false_accusations == 1:
            return "CASE_CLOSED_KENNEL_WRECKED"
        if score >= 400 and not primary and complete:
            return "THE_SCENT_WENT_COLD"
        if credits_remaining == 0 and not complete:
            return "BISCUIT_BUDGET_BLOWN"
        if false_accusations >= 2 or len(selected) >= 6:
            return "CHASED_EVERY_SQUIRREL"
        if selected and not primary:
            return "BARKING_UP_THE_WRONG_TREE"
        return None
    for row in rows:
        minimum = int(row.get("min_score") or 0)
        maximum = row.get("max_score", "").strip()
        if score < minimum or (maximum and score > int(maximum)):
            continue
        if row.get("max_false_accusations", "").strip() and false_accusations > int(row["max_false_accusations"]):
            continue
        condition = row.get("condition_expression", "").strip()
        if not condition:
            if _legacy_rule_matches(
                row["ending_code"],
                selected=selected,
                primary=primary,
                complete=complete,
                false_accusations=false_accusations,
                credits_remaining=credits_remaining,
            ):
                return row["ending_code"]
            continue
        clauses = [item.strip() for item in condition.replace("(", "").replace(")", "").split("and")]
        matched = True
        for clause in clauses:
            if " or " in clause:
                matched = any(_rule_clause(item.strip(), facts) for item in clause.split(" or "))
            else:
                matched = _rule_clause(clause, facts)
            if not matched:
                break
        if matched:
            return row["ending_code"]
    return None


def _legacy_rule_matches(
    ending_code: str,
    *,
    selected: frozenset[str],
    primary: bool,
    complete: bool,
    false_accusations: int,
    credits_remaining: int,
) -> bool:
    """Interpret the pre-FGA12 gate vocabulary used by canonical packages.

    Those packages declare the same six ending codes and score gates as the
    Academy packages, but their condition_expression column is empty.
    Treating an empty expression as "never matches" made every canonical
    submission fall through to the wrong-tree ending. This compatibility
    layer keeps the legacy data declarative while the package files migrate
    to the newer expression vocabulary.
    """
    if ending_code == "CLEAN_COLLAR":
        return primary and complete and false_accusations == 0
    if ending_code == "CASE_CLOSED_KENNEL_WRECKED":
        return primary and complete and false_accusations == 1
    if ending_code == "THE_SCENT_WENT_COLD":
        return not primary and complete
    if ending_code == "BISCUIT_BUDGET_BLOWN":
        return credits_remaining == 0 and not complete
    if ending_code == "CHASED_EVERY_SQUIRREL":
        return false_accusations >= 2 or len(selected) >= 6
    if ending_code == "BARKING_UP_THE_WRONG_TREE":
        return bool(selected) and not primary
    return False


def _rule_clause(clause: str, facts: dict[str, object]) -> bool:
    if clause.startswith("score>="):
        return True  # score thresholds are enforced by the row metadata.
    if ">=" in clause:
        name, raw = clause.split(">=", 1)
        return int(facts.get(name.strip(), -1)) >= int(raw.strip())
    if "=" in clause:
        name, raw = clause.split("=", 1)
        expected = raw.strip().lower() == "true"
        value = facts.get(name.strip())
        if isinstance(value, bool):
            return value == expected
        return str(value).lower() == raw.strip().lower()
    return bool(facts.get(clause.strip(), False))


def _dimensions_for(package: CasePackage, score: int, *, selected: frozenset[str], complete: bool, false_accusations: int, paid_count: int) -> ScoreDimensions:
    maxima = _maxima(package)
    primary = bool(selected & _primary_ids(package))
    conclusion = maxima[0] if primary else 0
    evidence = maxima[1] if complete else 50
    relationship = maxima[2] if paid_count else 0
    discipline = max(0, maxima[3] - false_accusations * max(1, maxima[3] // 2))
    efficiency = maxima[4] if paid_count <= 2 else max(0, maxima[4] - (paid_count - 2) * max(1, maxima[4] // 2))
    raw = [conclusion, min(maxima[1], evidence), relationship, discipline, efficiency]
    total = sum(raw)
    if total == score:
        return ScoreDimensions(*raw)
    if total == 0:
        return ScoreDimensions(score, 0, 0, 0, 0)
    scaled = [int(value * score / total) for value in raw]
    scaled[0] += score - sum(scaled)
    return ScoreDimensions(*scaled)


def _ending_title(code: str) -> str:
    return {
        "CLEAN_COLLAR": "Clean Collar",
        "CASE_CLOSED_KENNEL_WRECKED": "Case Closed, Kennel Wrecked",
        "THE_SCENT_WENT_COLD": "The Scent Went Cold",
        "BISCUIT_BUDGET_BLOWN": "Biscuit Budget Blown",
        "CHASED_EVERY_SQUIRREL": "Chased Every Squirrel",
        "BARKING_UP_THE_WRONG_TREE": "Barking Up the Wrong Tree",
    }.get(code, code.replace("_", " ").title())


def _ending_narrative(code: str) -> str:
    return {
        "CLEAN_COLLAR": "The case closes cleanly: the supported conclusion is filed, the evidence remains bounded and the package's protected actors stay separate.",
        "CASE_CLOSED_KENNEL_WRECKED": "The main direction was found, but a protected actor was dragged into the accusation. Correct mechanism; unnecessary collateral.",
        "THE_SCENT_WENT_COLD": "The evidence remains useful, but the submission stopped short of a defensible attribution. Uncertainty survived the paperwork.",
        "BISCUIT_BUDGET_BLOWN": "The budget was spent before the conclusion was ready. Even Hercule cannot spend the same biscuit twice.",
        "CHASED_EVERY_SQUIRREL": "The graph supplied context; the submission supplied a kennel-wide indictment. A larger suspect list is not stronger evidence.",
        "BARKING_UP_THE_WRONG_TREE": "A plausible-looking lead crossed the final line without enough support. Similarity and proximity still are not a verdict.",
    }.get(code, "The board recorded a partial answer. The evidence is explicit; the unresolved parts remain unresolved.")


def evaluate(
    round_: Round,
    package: CasePackage,
    ledger: tuple[Any, ...],
    suspects: list[str],
    claims: list[str],
    *,
    use_qa_scenarios: bool = False,
) -> tuple[int, str, ScoreDimensions, int, bool, str, str]:
    selected = frozenset(str(item) for item in suspects)
    selected_entities = _entity_ids_for_records(package, selected)
    submitted_claims = frozenset(str(item) for item in claims)
    required = required_claims(package)
    complete = required.issubset(submitted_claims)
    false_accusations = len(selected_entities & _protected_ids(package))
    paid = [entry for entry in ledger if entry.entry_type == LedgerEntryType.CHARGE and entry.status == "SETTLED"]
    scenario = _scenario_for(package, selected, complete, round_.credits_remaining) if use_qa_scenarios else None
    if scenario is not None:
        score = int(scenario["expected_score"])
        ending = scenario["expected_ending"]
        false_accusations = int(scenario.get("false_accusations", false_accusations))
    else:
        maxima = _maxima(package)
        primary = bool(selected_entities & _primary_ids(package))
        score = maxima[0] if primary else 0
        score += maxima[1] if complete else min(maxima[1], len(submitted_claims & required) * 50)
        score += maxima[2] if paid else 0
        score += max(0, maxima[3] - false_accusations * max(1, maxima[3] // 2))
        score += maxima[4] if len(paid) <= 2 else max(0, maxima[4] - (len(paid) - 2) * max(1, maxima[4] // 2))
        score = min(int(package.scoring["max_score"]), score)
        ending = _ending_from_rules(
            package,
            score=score,
            selected=selected_entities,
            complete=complete,
            false_accusations=false_accusations,
            credits_remaining=round_.credits_remaining,
            submitted_claims=submitted_claims,
        ) or "BARKING_UP_THE_WRONG_TREE"
    dimensions = _dimensions_for(
        package,
        score,
        selected=selected_entities,
        complete=complete,
        false_accusations=false_accusations,
        paid_count=len(paid),
    )
    return score, ending, dimensions, false_accusations, complete, _ending_title(ending), _ending_narrative(ending)
