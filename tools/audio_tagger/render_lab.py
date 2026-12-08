from __future__ import annotations

import argparse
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

LAB_STATE = "var stationChanges = new Map();"
LAB_RESET = "$('radio-reset').addEventListener('click', () => stationChanges.clear());"
LAB_RUNTIME = """function rank(){const goal=target(),graphOn=$('graph-toggle').checked,exploreOn=$('explore-toggle').checked;const lastPlayedAt=new Map(path.map((id,index)=>[id,index]));return window.FgaRadioSelector.rankRadioCandidates({songs,graph:GRAPH,policy:POLICY,currentTrackId:currentId,target:goal,lastPlayedAt,stationChanges,atMs:path.length,explorationEnabled:exploreOn,graphEnabled:graphOn}).map(item=>({...item,song:item.track}))}
function selectNext(stationChange=false){const ranked=rank(),chosen=choose(ranked);if(!chosen)return;if(stationChange){stationChanges.set(currentId,(stationChanges.get(currentId)||0)+1);queuedId=chosen.song.id;trace.push({pressure:pressure(),target:target(),current:currentId,previous:previousId,queued:chosen.song.id,stationChange:true,stationChanges:stationChanges.get(currentId),probability:chosen.probability,factors:chosen.factors,neighbours:GRAPH.edges.filter(e=>e.source===currentId).map(e=>({id:e.target,weight:e.weight}))});renderRadio();return}previousId=currentId;currentId=queuedId||chosen.song.id;queuedId=null;path=[...path.filter(id=>id!==currentId),currentId].slice(-Number(POLICY.recent_limit));trace.push({pressure:pressure(),target:target(),current:currentId,previous:previousId,chosen:currentId,stationChange:false,probability:chosen.probability,factors:chosen.factors,neighbours:GRAPH.edges.filter(e=>e.source===previousId).map(e=>({id:e.target,weight:e.weight}))});selectedId=currentId;renderRadio()}"""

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
            song["file"] = f"{base}/{Path(str(song.get('file', ''))).name}"
    selector_source = SELECTOR.read_text(encoding="utf-8").replace("export function rankRadioCandidates", "function rankRadioCandidates")
    selector = "(function () {\n" + selector_source + "\nwindow.FgaRadioSelector = { rankRadioCandidates };\n})();\n"
    rendered = template.replace("__FGA_RADIO_TAGS__", json.dumps(tags, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_GRAPH__", json.dumps(graph, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_DETAILS__", json.dumps(details, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_RULES__", json.dumps(rules, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_POLICY__", json.dumps(policy, ensure_ascii=False, separators=(",", ":")))
    rendered = rendered.replace("__FGA_RADIO_SELECTOR__", selector)
    rendered = rendered.replace("<script>\n", f"<script>\n{LAB_STATE}\n", 1)
    rendered = rendered.replace("</script>", f"{LAB_RUNTIME}\n{LAB_RESET}\n</script>", 1)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(rendered, encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render the standalone FGA radio lab.")
    parser.add_argument("--output", type=Path, default=ROOT / "apps/web/public/interactive/fga-radio-lab.html")
    parser.add_argument("--audio-base", help="Base URL for browser audio previews in an exported demo.")
    args = parser.parse_args()
    render(args.output, audio_base=args.audio_base)
