import json
from pathlib import Path

from PIL import Image, ImageDraw

from scripts.validate_player_engine_run import _screen_name, validate_run


def test_validator_prefers_the_observed_board_url_after_comic_completion() -> None:
    assert _screen_name("http://127.0.0.1:8000/rounds/test/board", {"action": "play_comic"}) == "board"


def test_validator_rejects_a_collapsed_dark_comic_capture(tmp_path: Path) -> None:
    screenshot = tmp_path / "collapsed-comic.png"
    image = Image.new("RGB", (1440, 900), (0, 0, 0))
    ImageDraw.Draw(image).rectangle((72, 48, 600, 260), fill=(255, 248, 220))
    image.save(screenshot)

    run_log = tmp_path / "run.jsonl"
    records = [
        {
            "sequence": 1,
            "timestamp": "2026-12-10T18:00:00Z",
            "phase": "engine",
            "status": "ready",
            "action": "launch_chrome",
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
            "target": "http://127.0.0.1:8000/rounds/test/intro?page=1",
            "media": {"screenshot": str(screenshot)},
        },
        {
            "sequence": 5,
            "timestamp": "2026-12-10T18:00:04Z",
            "phase": "engine",
            "status": "completed",
            "action": "scenario_complete",
        },
    ]
    run_log.write_text("\n".join(json.dumps(record) for record in records) + "\n", encoding="utf-8")

    result = validate_run(run_log, root=tmp_path, catalog_path=Path("missing-catalog.json"))

    assert result["verdict"] == "FAIL"
    assert any("comic art is overwhelmingly dark" in problem for problem in result["screenshots"][0]["problems_detected"])


def test_validator_rejects_a_collapsed_dark_resolution_comic_capture(tmp_path: Path) -> None:
    screenshot = tmp_path / "collapsed-resolution-comic.png"
    image = Image.new("RGB", (1440, 900), (0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle((164, 389, 1275, 406), fill=(35, 29, 24))
    draw.rounded_rectangle((222, 414, 630, 522), radius=18, fill=(255, 248, 220))
    image.save(screenshot)

    run_log = tmp_path / "resolution-run.jsonl"
    records = [
        {
            "sequence": 1,
            "timestamp": "2026-12-10T18:00:00Z",
            "phase": "engine",
            "status": "ready",
            "action": "launch_chrome",
            "capturePlan": {"seed": 8, "maxScreenshots": 10, "selectedStepIndexes": [0]},
        },
        {
            "sequence": 2,
            "timestamp": "2026-12-10T18:00:01Z",
            "step": 1,
            "phase": "step",
            "source": "scenario",
            "status": "passed",
            "action": "wait_for",
            "target": "resolution",
            "caseId": "ACADEMY_T01",
        },
        {
            "sequence": 3,
            "timestamp": "2026-12-10T18:00:02Z",
            "step": 1,
            "phase": "media",
            "status": "running",
            "action": "capture_screenshot",
            "target": "http://127.0.0.1:8000/rounds/test/resolution",
            "media": {"screenshot": str(screenshot)},
        },
        {
            "sequence": 4,
            "timestamp": "2026-12-10T18:00:03Z",
            "phase": "engine",
            "status": "completed",
            "action": "scenario_complete",
        },
    ]
    run_log.write_text("\n".join(json.dumps(record) for record in records) + "\n", encoding="utf-8")

    result = validate_run(run_log, root=tmp_path, catalog_path=Path("missing-catalog.json"))

    assert result["verdict"] == "FAIL"
    assert any("resolution comic art is overwhelmingly dark" in problem for problem in result["screenshots"][0]["problems_detected"])
