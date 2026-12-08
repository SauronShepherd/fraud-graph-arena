from pathlib import Path


ROOT = Path(__file__).parents[2]


def test_radio_renderer_and_local_demo_use_application_relative_audio() -> None:
    renderer = (ROOT / "tools/audio_tagger/render_lab.py").read_text(encoding="utf-8")
    demo = (ROOT / "apps/web/public/interactive/fga-radio-lab.html").read_text(encoding="utf-8")
    assert "audio_base" not in renderer
    assert "--audio-base" not in renderer
    assert "raw.githubusercontent.com" not in demo
    assert "/assets/audio/" in demo
