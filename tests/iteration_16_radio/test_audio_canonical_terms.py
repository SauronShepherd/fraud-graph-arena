from pathlib import Path


ROOT = Path(__file__).parents[2]


def test_music_generators_and_generated_catalog_do_not_reintroduce_migration_terms() -> None:
    paths = [
        ROOT / "scripts/analyze_audio_catalog.py",
        ROOT / "config/audio/song_tags.yaml",
        ROOT / "apps/web/public/audio/song_tags.json",
        ROOT / "apps/web/public/audio/song_graph.json",
        ROOT / "apps/web/public/audio/song_tag_details.json",
    ]
    forbidden = ("legacy-radio", "legacy_audio_", "legacy/audio", "/archive/")
    for path in paths:
        contents = path.read_text(encoding="utf-8").lower()
        assert not any(term in contents for term in forbidden), path
