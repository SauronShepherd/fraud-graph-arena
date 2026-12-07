from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import yaml


ROOT = Path(__file__).parents[2]
TEMPLATE = ROOT / "tools/audio_tagger/templates/fga-radio-lab.html"
TAGS = ROOT / "apps/web/public/audio/song_tags.json"
GRAPH = ROOT / "apps/web/public/audio/song_graph.json"
DETAILS = ROOT / "apps/web/public/audio/song_tag_details.json"
RULES = ROOT / "config/audio/tagging_rules.yaml"
POLICY = ROOT / "config/audio/radio_policy.yaml"
SELECTOR = ROOT / "apps/web/src/narrative/radioSelectorCore.js"


def render(output: Path, *, audio_base: str | None = None) -> None:
    template = TEMPLATE.read_text(encoding="utf-8")
    tags = json.loads(TAGS.read_text(encoding="utf-8"))
    graph = json.loads(GRAPH.read_text(encoding="utf-8"))
    details = json.loads(DETAILS.read_text(encoding="utf-8"))
    rules = yaml.safe_load(RULES.read_text(encoding="utf-8"))
    policy = yaml.safe_load(POLICY.read_text(encoding="utf-8"))
    if audio_base:
        tags = deepcopy(tags)
        base = audio_base.rstrip("/")
        for song in tags.get("songs", []):
            filename = Path(str(song.get("file", ""))).name
            song["file"] = f"{base}/{filename}"
    selector_source = SELECTOR.read_text(encoding="utf-8").replace("export function rankRadioCandidates", "function rankRadioCandidates")
    selector = "(function () {\n" + selector_source + "\nwindow.FgaRadioSelector = { rankRadioCandidates };\n})();\n"
    rendered = template.replace("__FGA_RADIO_TAGS__", json.dumps(tags, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_GRAPH__", json.dumps(graph, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_DETAILS__", json.dumps(details, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_RULES__", json.dumps(rules, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_POLICY__", json.dumps(policy, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_SELECTOR__", selector)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    render(ROOT / "apps/web/public/interactive/fga-radio-lab.html")
