from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from fraud_graph_arena.genie import (
    CANONICAL_SQL_DIALECT,
    ExecutionTarget,
    GenieApplicationService,
    GenieRequest,
    GenieStatus,
    render_sql,
)


ROOT = Path(__file__).parents[2]
CORPUS_PATH = ROOT / "tests/fixtures/genie/english_queries_v1.yaml"
CORPUS = yaml.safe_load(CORPUS_PATH.read_text(encoding="utf-8"))
CASES: tuple[dict[str, Any], ...] = tuple(CORPUS["cases"])
SERVICE = GenieApplicationService()


def test_corpus_is_declarative_large_and_structurally_strict() -> None:
    assert set(CORPUS) == {"version", "sql_contract", "cases"}
    assert CORPUS["version"] == 1
    assert CORPUS["sql_contract"] == "canonical"
    assert len(CASES) >= 1000
    assert len({case["test_id"] for case in CASES}) == len(CASES)
    assert len({case["prompt"].casefold() for case in CASES}) == len(CASES)
    assert all(set(case) == {"test_id", "description", "prompt", "expected_sql"} for case in CASES)
    descriptions = {str(case["description"]).split(":", 1)[0] for case in CASES}
    assert {"COUNT_RECORDS", "COUNT_RELATIONSHIPS", "COUNT_BOTH", "LIST_RECORDS", "LIST_RELATIONSHIPS", "LIST_CASES", "MULTI_OPERATION", "FALLBACK_OPEN_ENDED", "REFUSED_PROTECTED", "UNSAFE_INPUT"} <= descriptions


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["test_id"])
def test_every_english_prompt_matches_its_declared_sql(case: dict[str, Any]) -> None:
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
