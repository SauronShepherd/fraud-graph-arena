"""Generate the human-review and migration summary reports from checked-in data."""

from __future__ import annotations

import json
from pathlib import Path

import yaml


ROOT = Path(__file__).parents[2]


def main() -> None:
    tags = yaml.safe_load((ROOT / "config/audio/song_tags.yaml").read_text(encoding="utf-8"))
    details = json.loads((ROOT / "apps/web/public/audio/song_tag_details.json").read_text(encoding="utf-8"))
    lines = [
        "# Human tag review",
        "",
        "Generated from `config/audio/song_tags.yaml` and `song_tag_details.json`.",
        "Memberships are numeric values in `[0, 1]`; instrument percentages are",
        "the union of approved time segments. The current detector status is",
        f"`{tags['instrument_detection']['status']}` and therefore no instrument",
        "percentage is invented.",
        "",
        "| # | ID | Title | Role | slow | sad | melancholic | joyful | hopeful | Instruments (% time) |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for index, song in enumerate(tags["songs"]):
        memberships = song.get("memberships", {})
        instrument_percent = details["songs"].get(song["id"], {}).get("instrument_time_percent", {})
        instruments = ", ".join(f"{key} {value:.2f}%" for key, value in instrument_percent.items() if value) or "no confident segment"
        lines.append(
            f"| {index:02d} | `{song['id']}` | {song['title']} | `{song['role']}` | "
            f"{memberships.get('slow', 0):.2f} | {memberships.get('sad', 0):.2f} | "
            f"{memberships.get('melancholic', 0):.2f} | {memberships.get('joyful', 0):.2f} | "
            f"{memberships.get('hopeful', 0):.2f} | {instruments} |"
        )
    lines.extend([
        "",
        "Review decision: the menu, opening and closing role contracts are covered",
        "by automated tests. Human review should focus on changes to the rules,",
        "overrides and any future instrument model provenance before publishing a",
        "new generated catalogue.",
    ])
    report_dir = ROOT / "reports/audio-migration"
    report_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "02-tag-review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
