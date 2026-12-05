from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from fraud_graph_arena.genie import (
    CANONICAL_SQL_DIALECT,
    ExecutionTarget,
    GenieApplicationService,
    GenieRequest,
    GenieStatus,
    render_sql,
)
from tests.fixtures.genie.loader import load_corpus


ROOT = Path(__file__).parents[2]
MANIFEST_PATH = ROOT / "tests/fixtures/genie/english_queries.yaml"
CORPUS, GROUP_CASES = load_corpus(MANIFEST_PATH)
CASES: tuple[dict[str, Any], ...] = tuple(case for _, case in GROUP_CASES)
SERVICE = GenieApplicationService()


def pytest_generate_tests(metafunc):  # type: ignore[no-untyped-def]
    if not {"group_id", "case"}.issubset(metafunc.fixturenames):
        return
    selected = set(metafunc.config.getoption("--genie-group") or ())
    available = {group_id for group_id, _ in GROUP_CASES}
    unknown = selected - available
    if unknown:
        raise pytest.UsageError(f"unknown Genie prompt group(s): {', '.join(sorted(unknown))}")
    values = tuple(item for item in GROUP_CASES if not selected or item[0] in selected)
    metafunc.parametrize(
        ("group_id", "case"),
        values,
        ids=[f"{group_id}/{case['test_id']}" for group_id, case in values],
    )


def test_corpus_is_declarative_large_and_structurally_strict() -> None:
    assert set(CORPUS) == {"version", "sql_contract", "groups"}
    assert CORPUS["version"] == 1
    assert CORPUS["sql_contract"] == "canonical"
    groups = CORPUS["groups"]
    assert groups and len({group["id"] for group in groups}) == len(groups)
    assert {group["id"] for group in groups} == {
        "count_records",
        "count_relationships",
        "count_both",
        "list_records",
        "list_relationships",
        "list_cases",
        "multi_operation",
        "fallback_open_ended",
        "fallback_ambiguous",
        "refused_protected",
        "unsafe_input",
        "fallback_unknown",
    }
    assert len(CASES) >= 1000
    assert len({case["test_id"] for case in CASES}) == len(CASES)
    assert len({case["prompt"].casefold() for case in CASES}) == len(CASES)
    assert all(set(case) == {"test_id", "description", "prompt", "expected_sql"} for case in CASES)
    assert all(str(group["description"]).strip() for group in groups)
    assert all(group_id in {group["id"] for group in groups} for group_id, _ in GROUP_CASES)


def test_every_english_prompt_matches_its_declared_sql(group_id: str, case: dict[str, Any]) -> None:
    assert group_id
    response = SERVICE.execute(GenieRequest(command=case["prompt"], request_id=case["test_id"]))
    expected = list(case["expected_sql"])
    actual = [operation.sql.sql for operation in response.operations if operation.sql is not None]

    if expected:
        assert response.status == GenieStatus.COMPLETED
        assert len(response.operations) == len(expected)
        assert actual == expected
        for operation, expected_sql in zip(response.operations, expected, strict=True):
            assert operation.route == "LOCAL_FAST_PATH"
            assert operation.intent is not None
            assert operation.sql is not None
            assert operation.sql.dialect == CANONICAL_SQL_DIALECT
            assert render_sql(operation.intent, dialect=ExecutionTarget.AUTO).sql == expected_sql
            assert render_sql(operation.intent, dialect=ExecutionTarget.LAKEBASE).sql == expected_sql
            assert render_sql(operation.intent, dialect=ExecutionTarget.DATABRICKS_SQL).sql == expected_sql
            assert render_sql(operation.intent, dialect=ExecutionTarget.GENIE).sql == expected_sql
            lowered = expected_sql.lower()
            assert all(marker not in lowered for marker in ("sda_dev", "sandbox", "fga_active_", "truth"))
    else:
        assert actual == []
        assert response.status in {
            GenieStatus.NOT_UNDERSTOOD,
            GenieStatus.REFUSED,
            GenieStatus.UNSAFE,
            GenieStatus.UNAVAILABLE,
        }
