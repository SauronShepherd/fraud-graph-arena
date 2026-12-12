import json
import binascii
import struct
import zlib
from pathlib import Path

from scripts.validate_player_engine_run import validate_run


def _write_run(path: Path, *, failed: bool = False) -> None:
    records = [
        {
            "sequence": 1,
            "timestamp": "2026-12-10T18:00:00Z",
            "step": 1,
            "phase": "engine",
            "status": "ready",
            "action": "launch_chrome",
            "caseIds": ["ACADEMY_T01"],
            "capturePlan": {"seed": 7, "maxScreenshots": 10, "selectedStepIndexes": [0]},
        },
        {
            "sequence": 2,
            "timestamp": "2026-12-10T18:00:01Z",
            "step": 1,
            "phase": "step",
            "source": "scenario",
            "status": "running",
            "action": "mark",
            "caseId": "ACADEMY_T01",
        },
        {
            "sequence": 3,
            "timestamp": "2026-12-10T18:00:02Z",
            "step": 1,
            "phase": "step",
            "source": "scenario",
            "status": "failed" if failed else "passed",
            "action": "mark",
            "caseId": "ACADEMY_T01",
        },
        {
            "sequence": 4,
            "timestamp": "2026-12-10T18:00:03Z",
            "step": 2,
            "phase": "engine",
            "status": "completed",
            "action": "scenario_complete",
        },
    ]
    path.write_text("\n".join(json.dumps(record) for record in records) + "\n", encoding="utf-8")


def _write_png(path: Path, *, width: int = 1440, height: int = 900) -> None:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    row = b"\x00" + (b"\xff\xff\xff" * width)
    raw = row * height
    payload = b"\x89PNG\r\n\x1a\n"
    payload += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    payload += chunk(b"IDAT", zlib.compress(raw, 9))
    payload += chunk(b"IEND", b"")
    path.write_bytes(payload)


def _write_capture_run(path: Path, screenshot: Path) -> None:
    records = [
        {
            "sequence": 1,
            "timestamp": "2026-12-10T18:00:00Z",
            "step": 1,
            "phase": "engine",
            "status": "ready",
            "action": "launch_chrome",
            "caseIds": ["ACADEMY_T01"],
            "capturePlan": {"seed": 7, "maxScreenshots": 10, "selectedStepIndexes": [0]},
        },
        {
            "sequence": 2,
            "timestamp": "2026-12-10T18:00:01Z",
            "step": 1,
            "phase": "step",
            "source": "scenario",
            "status": "running",
            "action": "mark",
            "caseId": "ACADEMY_T01",
        },
        {
            "sequence": 3,
            "timestamp": "2026-12-10T18:00:02Z",
            "step": 1,
            "phase": "step",
            "source": "scenario",
            "status": "passed",
            "action": "mark",
            "caseId": "ACADEMY_T01",
        },
        {
            "sequence": 4,
            "timestamp": "2026-12-10T18:00:03Z",
            "step": 1,
            "phase": "media",
            "status": "running",
            "action": "capture_screenshot",
            "target": "http://127.0.0.1:8000/",
            "media": {"screenshot": str(screenshot)},
        },
        {
            "sequence": 5,
            "timestamp": "2026-12-10T18:00:04Z",
            "step": 1,
            "phase": "engine",
            "status": "completed",
            "action": "scenario_complete",
        },
    ]
    path.write_text("\n".join(json.dumps(record) for record in records) + "\n", encoding="utf-8")


def test_validator_accepts_complete_run_without_visual_requirement(tmp_path: Path) -> None:
    run_log = tmp_path / "run.jsonl"
    _write_run(run_log)

    result = validate_run(run_log, root=tmp_path, catalog_path=Path("missing-catalog.json"))

    assert result["verdict"] == "NO VERIFICADO"
    assert any(check["name"] == "scenario-completion" and check["verdict"] == "PASS" for check in result["checks"])
    assert any(check["name"] == "screenshot-integrity" and check["verdict"] == "NO VERIFICADO" for check in result["checks"])


def test_validator_fails_a_failed_event(tmp_path: Path) -> None:
    run_log = tmp_path / "run.jsonl"
    _write_run(run_log, failed=True)

    result = validate_run(run_log, root=tmp_path, catalog_path=Path("missing-catalog.json"))

    assert result["verdict"] == "FAIL"
    assert any(finding["id"] == "scenario-failures" for finding in result["findings"])


def test_validator_rejects_a_blank_or_loading_capture(tmp_path: Path) -> None:
    run_log = tmp_path / "run.jsonl"
    screenshot = tmp_path / "blank.png"
    _write_png(screenshot)
    _write_capture_run(run_log, screenshot)

    result = validate_run(run_log, root=tmp_path, catalog_path=Path("missing-catalog.json"))

    assert result["verdict"] == "FAIL"
    assert any("implausibly small" in problem for problem in result["screenshots"][0]["problems_detected"])


def test_player_engine_stabilizes_the_board_before_capturing_after_a_comic() -> None:
    source = (Path(__file__).parents[2] / "apps/web/scripts/player-engine.mjs").read_text(encoding="utf-8")

    assert 'if (step.action === "play_comic")' in source
    assert 'this.page.locator("main.board-shell").waitFor' in source
    assert 'this.page.locator("#board-title").waitFor' in source
    assert 'this.page.locator(".graph-canvas").waitFor' in source


def test_player_engine_waits_for_genie_ready_before_capturing_a_query() -> None:
    source = (Path(__file__).parents[2] / "apps/web/scripts/player-engine.mjs").read_text(encoding="utf-8")

    assert 'step.action === "press" && step.key === "Enter" && !step.target' in source
    assert 'this.page.locator(".typewriter-line").last().waitFor' in source
    assert 'this.page.locator(".typewriter-roll__status").filter({ hasText: "READY" })' in source


def test_player_engine_waits_for_comic_art_before_capturing_a_vignette() -> None:
    source = (Path(__file__).parents[2] / "apps/web/scripts/player-engine.mjs").read_text(encoding="utf-8")

    assert 'this.page.locator(".comic-experience .panel-by-panel--immersive")' in source
    assert 'image.naturalWidth > 0 && image.naturalHeight > 0' in source


def test_player_engine_keeps_all_controls_and_run_state_in_one_collapsible_rail() -> None:
    source = (Path(__file__).parents[2] / "apps/web/scripts/player-engine.mjs").read_text(encoding="utf-8")

    assert "<main id='layout' class='layout'>" in source
    assert source.count("class='control-rail'") == 1
    assert source.count("id='summary'") == 1
    assert source.count("id='state'") == 1
    assert "data-control='toggle-rail'" in source
    assert ".layout{display:grid;grid-template-columns:minmax(290px,360px) minmax(0,1fr)" in source
    assert ".layout.rail-collapsed" in source
    assert "minmax(300px,24vw)" not in source
    assert "<section><h2>Run summary" not in source
