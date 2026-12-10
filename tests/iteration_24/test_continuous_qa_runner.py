from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = ROOT / "scripts" / "run_continuous_qa.py"
SPEC = importlib.util.spec_from_file_location("run_continuous_qa", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_player_command_is_local_reproducible_and_bounded() -> None:
    command = MODULE.build_player_command(
        base_url="http://127.0.0.1:8010",
        seed=20261220,
        profile="methodical",
        speed="fast",
        panel_port=8800,
    )

    assert command[0] == "node"
    assert "--all" in command
    assert "--exit-on-complete" in command
    assert "--screenshots" in command
    assert command[command.index("--seed") + 1] == "20261220"
    assert command[command.index("--base-url") + 1] == "http://127.0.0.1:8010"


def test_report_name_contains_cycle_and_seed(tmp_path: Path) -> None:
    report = MODULE._report_name(tmp_path, 3, 20261222)

    assert report.parent == tmp_path
    assert "cycle-0003" in report.name
    assert "seed-20261222" in report.name


def test_temporary_sqlite_cleanup_removes_sidecars(tmp_path: Path) -> None:
    database = tmp_path / "cycle.sqlite3"
    for path in (database, Path(str(database) + "-wal"), Path(str(database) + "-shm")):
        path.write_bytes(b"temporary")

    MODULE._cleanup_sqlite(database)

    assert not database.exists()
    assert not Path(str(database) + "-wal").exists()
    assert not Path(str(database) + "-shm").exists()
