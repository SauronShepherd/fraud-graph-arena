from __future__ import annotations

import pytest

from fraud_graph_arena.genie import ExecutionTarget, render_sql
from fraud_graph_arena.genie_emulator import (
    DATABRICKS_FAST_PATH,
    LIVE_GENIE_REQUIRED,
    LOCAL_FAST_PATH,
    REFUSED_PROTECTED_DATA,
    LocalGenieEmulator,
)


def test_simple_command_is_classified_before_provider_use():
    decision = LocalGenieEmulator().classify("How many records are available for case_id ACADEMY_T02?")

    assert decision.route == LOCAL_FAST_PATH
    assert decision.intent is not None
    assert decision.intent.operation == "COUNT"
    assert decision.intent.subject == "RECORDS"
    assert decision.intent.case_id == "ACADEMY_T02"


def test_guided_connected_record_query_is_a_bounded_listing():
    decision = LocalGenieEmulator().classify(
        "Show the records connected to the 120 BSC shortage."
    )

    assert decision.route == LOCAL_FAST_PATH
    assert decision.intent is not None
    assert decision.intent.operation == "LIST"
    assert decision.intent.subject == "RECORDS"


@pytest.mark.parametrize(
    "question",
    [
        "Why is this entity connected to the supplier?",
        "Create a graph projection and predict fraud tomorrow",
        "Find similar entities for this record",
        "¿Quién es el culpable?",
    ],
)
def test_open_ended_commands_are_left_for_real_genie_or_an_upper_layer(question: str):
    decision = LocalGenieEmulator().classify(question)

    assert decision.route == (REFUSED_PROTECTED_DATA if "culpable" in question else LIVE_GENIE_REQUIRED)
    assert decision.intent is None


def test_protected_question_never_becomes_a_fast_path_intent():
    decision = LocalGenieEmulator().classify("Who is the correct suspect and what is the ending_code?")

    assert decision.route == REFUSED_PROTECTED_DATA
    assert decision.reason == "protected_truth_or_answer_key"


def test_local_result_contains_the_same_canonical_intent_used_for_routing():
    response = LocalGenieEmulator().ask("¿Cuántos registros hay para case_id ACADEMY_T02?")

    assert response.route == LOCAL_FAST_PATH
    assert response.intent is not None
    assert response.intent.operation == "COUNT"
    assert response.intent.subject == "RECORDS"
    assert response.rows[0]["case_id"] == "ACADEMY_T02"


def test_count_both_subjects_is_explicit_and_deterministic():
    decision = LocalGenieEmulator().classify(
        "How many records and relationships are available for case_id ACADEMY_T02?"
    )

    assert decision.route == LOCAL_FAST_PATH
    assert decision.intent is not None
    assert decision.intent.subject == "RECORDS_AND_RELATIONSHIPS"


@pytest.mark.parametrize(
    "question",
    [
        "Which cases are available?",
        "¿Qué casos están disponibles?",
        "List all cases",
    ],
)
def test_published_case_catalog_is_a_closed_listing(question: str):
    decision = LocalGenieEmulator().classify(question)

    assert decision.route == LOCAL_FAST_PATH
    assert decision.intent is not None
    assert decision.intent.operation == "LIST"
    assert decision.intent.subject == "CASES"


def test_case_catalogue_detection_does_not_match_an_unavailable_substring():
    decision = LocalGenieEmulator().classify("Which cases are unavailable?")

    assert decision.route == LIVE_GENIE_REQUIRED
    assert decision.intent is None


def test_subject_without_an_operation_is_not_assumed_to_be_a_listing():
    decision = LocalGenieEmulator().classify("Records for case_id ACADEMY_T02")

    assert decision.route == LIVE_GENIE_REQUIRED
    assert decision.reason == "no_supported_operation"


def test_listing_two_subjects_is_not_guessed():
    decision = LocalGenieEmulator().classify("List records and relationships for case_id ACADEMY_T02")

    assert decision.route == LIVE_GENIE_REQUIRED
    assert decision.reason == "listing_two_subjects_is_not_supported"


def test_databricks_fast_path_is_read_only_and_allowlisted():
    sql = LocalGenieEmulator().databricks_sql(
        "How many records are available for case_id ACADEMY_T02?",
        catalog="sda_dev",
        schema="sandbox",
    )
    lowered = sql.lower()

    assert lowered.startswith("select")
    assert "genie_records" in lowered
    assert "genie_publications" in lowered
    assert all(token not in lowered for token in ("truth", "insert", "update", "delete", "merge", "drop"))
    assert ":case_id" in lowered
    assert "academy_t02" not in lowered

    intent = LocalGenieEmulator().classify(
        "How many records are available for case_id ACADEMY_T02?"
    ).intent
    assert intent is not None
    assert sql == render_sql(intent, dialect=ExecutionTarget.DATABRICKS_SQL).sql


def test_databricks_plan_is_explicitly_labelled_and_contains_the_same_intent():
    plan = LocalGenieEmulator().databricks_plan(
        "How many records are available for case_id ACADEMY_T02?"
    )

    assert plan.status == "READY"
    assert plan.route == DATABRICKS_FAST_PATH
    assert plan.intent is not None
    assert plan.intent.case_id == "ACADEMY_T02"
    assert plan.to_dict()["intent"]["rule_version"] == "fga17-genie-in-my-local-v1"


def test_databricks_plan_does_not_emit_sql_for_live_genie_questions():
    plan = LocalGenieEmulator().databricks_plan("Explain why this graph proves fraud")

    assert plan.status == "DEFERRED"
    assert plan.route == LIVE_GENIE_REQUIRED
    assert plan.sql == ""


def test_databricks_renderer_fails_closed_for_non_fast_path_commands():
    with pytest.raises(ValueError, match="not eligible"):
        LocalGenieEmulator().databricks_sql("Explain why this graph proves fraud")


def test_filter_values_cannot_inject_sql():
    decision = LocalGenieEmulator().classify("How many records for case_id ACADEMY_T02' OR 1=1?")

    assert decision.route == LIVE_GENIE_REQUIRED
    assert decision.intent is None


def test_boolean_tautology_cannot_be_smuggled_as_a_natural_language_filter():
    decision = LocalGenieEmulator().classify("How many records and 1=1?")

    assert decision.route == LIVE_GENIE_REQUIRED
    assert decision.reason == "sql_like_or_quoted_input"
