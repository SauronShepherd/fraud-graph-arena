from pathlib import Path

import pytest
from pydantic import ValidationError

from fraud_graph_arena.config import Settings


def test_production_requires_lakebase_round_state(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="Lakebase round repository"):
        Settings(
            environment="production",
            round_repository="memory",
            allowed_origins=["https://fga.example"],
        )


def test_production_rejects_wildcard_cors(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="origins must be explicit"):
        Settings(
            environment="production",
            round_repository="lakebase",
            lakebase_url="lakebase-test://unused",
            allowed_origins=["*"],
        )


def test_local_defaults_to_sqlite() -> None:
    assert Settings().round_repository == "sqlite"
