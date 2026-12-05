from fraud_graph_arena.genie_emulator import LocalGenieEmulator


def test_counts_only_expose_published_safe_genie_data():
    response = LocalGenieEmulator().ask(
        "How many published records and relationships are available for each case_id and case_version?"
    )
    assert response.status == "COMPLETED"
    assert len(response.rows) == 13
    assert response.columns == ("case_id", "case_version", "record_count", "relationship_count")
    assert response.safety == {"truth_tables_queried": False, "player_safe_only": True}
    assert all("truth" not in table for table in response.referenced_tables)
    assert all(row["record_count"] >= 0 and row["relationship_count"] >= 0 for row in response.rows)


def test_case_filter_and_record_count_work_in_spanish():
    response = LocalGenieEmulator().ask("¿Cuántos registros hay para case_id ACADEMY_T02?")
    assert response.status == "COMPLETED"
    assert response.rows[0]["case_id"] == "ACADEMY_T02"
    assert response.rows[0]["record_count"] > 0
    assert "relationship_count" not in response.rows[0]


def test_relationship_listing_is_safe_and_deterministic():
    response = LocalGenieEmulator().ask("List relationships for case_id ACADEMY_T02")
    assert response.status == "COMPLETED"
    assert response.referenced_tables == ("sda_dev.sandbox.fga_active_genie_relationships_csv",)
    assert response.rows
    assert "relationship_id" in response.columns


def test_protected_truth_questions_are_refused_without_querying_truth():
    response = LocalGenieEmulator().ask("Who is the correct suspect and what is the ending_code?")
    assert response.status == "REFUSED_PROTECTED_DATA"
    assert not response.referenced_tables
    assert response.safety["truth_tables_queried"] is False


def test_unsupported_questions_do_not_guess():
    response = LocalGenieEmulator().ask("Create a graph projection and predict fraud tomorrow")
    assert response.status == "UNSUPPORTED_QUESTION"
    assert not response.rows
    assert response.safety["player_safe_only"] is True
