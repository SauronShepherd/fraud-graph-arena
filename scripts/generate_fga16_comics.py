"""Generate the FGA-16 YAML comic scripts and stable panel asset names."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]
CASE_ROOT = ROOT / "case-packages"
SOURCE_ROOT = ROOT / "apps" / "web" / "public" / "assets" / "legacy" / "cases"
TARGET_ROOT = SOURCE_ROOT / "fga16"
MUSIC_URL = "/assets/legacy/audio/legacy-navigation-theme.mp3"


CASES: dict[str, dict[str, Any]] = {
    "academy-001": {"case_id": "ACADEMY_001", "code": "T0", "title": "The Empty Evidence Board", "theme": "a safe first room", "opening": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "closing": {"EXCELLENT": ["ENV-CLOSURE-ROOM.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
    "academy-t01": {"case_id": "ACADEMY_T01", "code": "T1", "title": "The Empty Bowl", "theme": "a register that comes up short", "opening": ["ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-NEON-TRADING.png"], "closing": {"EXCELLENT": ["ENV-CLOSURE-ROOM.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
    "academy-t02": {"case_id": "ACADEMY_T02", "code": "T2", "title": "The Obvious Biscuit Thief", "theme": "a connection that may be only a coincidence", "opening": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "closing": {"EXCELLENT": ["ENV-CLOSURE-ROOM.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
    "academy-t03": {"case_id": "ACADEMY_T03", "code": "T3", "title": "Two Collars, One Dog", "theme": "timestamps that disagree until normalized", "opening": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-OFFSHORE-ARCHIVE.png", "ENV-CLOSURE-ROOM.png"], "closing": {"EXCELLENT": ["ENV-CLOSURE-ROOM.png", "ENV-OFFSHORE-ARCHIVE.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
    "adult-bone-ledger": {"case_id": "BONE_LEDGER", "code": "A1", "title": "The Bone Ledger", "theme": "polished books hiding liabilities", "opening": [f"A1-OPEN-{i:02d}.png" for i in range(1, 5)], "closing": {"EXCELLENT": [f"A1-CLEAN-{i:02d}.png" for i in range(1, 4)], "PARTIAL": [f"A1-PARTIAL-{i:02d}.png" for i in range(1, 4)], "FAILED": [f"A1-COLD-{i:02d}.png" for i in range(1, 4)]}},
    "adult-downline": {"case_id": "DOWNLINE", "code": "A2", "title": "The Downline", "theme": "affinity referrals and recycled deposits", "opening": [f"A2-OPEN-{i:02d}.png" for i in range(1, 5)], "closing": {"EXCELLENT": [f"A2-CLEAN-{i:02d}.png" for i in range(1, 4)], "PARTIAL": [f"A2-PARTIAL-{i:02d}.png" for i in range(1, 4)], "FAILED": [f"A2-COLD-{i:02d}.png" for i in range(1, 4)]}},
    "adult-phantom-vet": {"case_id": "PHANTOM_VET", "code": "A3", "title": "The Phantom Vet", "theme": "providers that exist only on paper", "opening": [f"A3-OPEN-{i:02d}.png" for i in range(1, 5)], "closing": {"EXCELLENT": [f"A3-CLEAN-{i:02d}.png" for i in range(1, 4)], "PARTIAL": ["A3-PARTIAL-01.png", "A3-PARTIAL-02.png", "A3-PARTIAL-02.png"], "FAILED": ["A3-PARTIAL-01.png", "A3-PARTIAL-02.png", "A3-PARTIAL-01.png"]}},
    "adult-golden-hydrant": {"case_id": "GOLDEN_HYDRANT", "code": "A4", "title": "The Golden Hydrant", "theme": "a procurement trail with a shine too bright", "opening": ["ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png", "ENV-OVERSEAS-PORT.png", "ENV-OFFSHORE-ARCHIVE.png"], "closing": {"EXCELLENT": ["ENV-CLOSURE-ROOM.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
    "puppy-maddog": {"case_id": "MADDOG", "code": "P1", "title": "The Maddogg Investment Kennel", "theme": "returns funded by later deposits", "opening": [f"P1-OPEN-{i:02d}.png" for i in range(1, 5)], "closing": {"EXCELLENT": [f"P1-CLEAN-{i:02d}.png" for i in range(1, 4)], "PARTIAL": [f"P1-PARTIAL-{i:02d}.png" for i in range(1, 4)], "FAILED": [f"P1-COLD-{i:02d}.png" for i in range(1, 4)]}},
    "puppy-ceo-barked-twice": {"case_id": "CEO_BARKED_TWICE", "code": "P2", "title": "The CEO Who Barked Twice", "theme": "a forged invoice and a compromised mailbox", "opening": [f"P2-OPEN-{i:02d}.png" for i in range(1, 5)], "closing": {"EXCELLENT": [f"P2-CLEAN-{i:02d}.png" for i in range(1, 4)], "PARTIAL": [f"P2-CLEAN-{i:02d}.png" for i in range(1, 4)], "FAILED": [f"P2-CLEAN-{i:02d}.png" for i in range(1, 4)]}},
    "puppy-biscuit-relief": {"case_id": "BISCUIT_RELIEF", "code": "P3", "title": "Biscuit Relief", "theme": "a charity appeal that takes a crooked turn", "opening": [f"P3-BUDGET-{i:02d}.png" for i in range(1, 4)], "closing": {"EXCELLENT": [f"P3-PARTIAL-{i:02d}.png" for i in range(1, 4)], "PARTIAL": [f"P3-PARTIAL-{i:02d}.png" for i in range(1, 4)], "FAILED": [f"P3-COLD-{i:02d}.png" for i in range(1, 4)]}},
    "senior-crypto-kennel-long-con": {"case_id": "CRYPTO_KENNEL_LONG_CON", "code": "S1", "title": "The Crypto Kennel Long Con", "theme": "a promise that keeps moving offshore", "opening": ["ENV-NEON-TRADING.png", "ENV-OFFSHORE-ARCHIVE.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "closing": {"EXCELLENT": ["ENV-CLOSURE-ROOM.png", "ENV-OFFSHORE-ARCHIVE.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
    "senior-love-leashes-offshore": {"case_id": "LOVE_LEASHES_OFFSHORE", "code": "S2", "title": "Love Leashes Offshore", "theme": "romance, money mules and a distant account", "opening": ["ENV-OFFSHORE-ARCHIVE.png", "ENV-LONELY-APARTMENT.png", "ENV-OVERSEAS-PORT.png", "ENV-CLOSURE-ROOM.png"], "closing": {"EXCELLENT": ["ENV-OVERSEAS-PORT.png", "ENV-OFFSHORE-ARCHIVE.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
    "senior-panama-pawpers": {"case_id": "PANAMA_PAWPERS", "code": "S3", "title": "The Panama Pawpers", "theme": "layered ownership and nominee companies", "opening": ["ENV-OVERSEAS-PORT.png", "ENV-OFFSHORE-ARCHIVE.png", "ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png"], "closing": {"EXCELLENT": ["ENV-CLOSURE-ROOM.png", "ENV-OFFSHORE-ARCHIVE.png", "ENV-CLOSURE-ROOM.png"], "PARTIAL": ["ENV-CLOSURE-ROOM.png", "ENV-LONELY-APARTMENT.png", "ENV-CLOSURE-ROOM.png"], "FAILED": ["ENV-CLOSURE-ROOM.png", "ENV-NEON-TRADING.png", "ENV-CLOSURE-ROOM.png"]}},
}


def _bubble(case: dict[str, Any], panel_index: int, speaker: str, text: str, *, appear: int, x: int, y: int, w: int, h: int, origin_x: int, origin_y: int, style: str = "speech") -> dict[str, Any]:
    return {"id": f"{case['code'].lower()}-{panel_index}-{speaker.lower()}", "speaker": speaker, "text": text, "appear_ms": appear, "visible_ms": 2200, "position": {"x": x, "y": y, "w": w, "h": h}, "origin": {"x": origin_x, "y": origin_y}, "style": style, "typewriter": {"chars_per_second": 38 if speaker == "HERCULE" else 34, "cursor": True}, "voice": {"enabled": True, "language": "en-US", "rate": 0.96 if speaker == "HERCULE" else 1.02, "pitch": 0.88 if speaker == "HERCULE" else 1.08}}


def _panel(case: dict[str, Any], kind: str, variant: str | None, index: int, source_name: str, beat: str, reply: str) -> dict[str, Any]:
    slug = case["case_id"]
    variant_token = f"_{variant}" if variant else ""
    target_name = f"{case['code']}_{kind}_{slug}{variant_token}_{index:02d}.png"
    shutil.copy2(SOURCE_ROOT / source_name, TARGET_ROOT / target_name)
    image_url = f"/assets/legacy/cases/fga16/{target_name}"
    return {
        "id": f"{case['code']}_{kind}_{slug}{variant_token}_{index:02d}",
        "position": index,
        "image_url": image_url,
        "duration_ms": 5200,
        "transition": ("fade", "slide-left", "zoom", "cut")[index % 4],
        "effect": ("rain", "lamp-flicker", "still", "ink-wash")[index % 4],
        "caption": beat,
        "bubbles": [
            _bubble(case, index, "HERCULE", beat, appear=300, x=5, y=5, w=37, h=24, origin_x=72, origin_y=100),
            _bubble(case, index, "PARTNER", reply, appear=2500, x=56, y=8, w=37, h=24, origin_x=15, origin_y=100),
        ],
    }


def _script(case: dict[str, Any]) -> dict[str, Any]:
    opening_beats = [
        f"The folder on the desk says {case['title']}. The rain says somebody wants it forgotten.",
        f"The first scent is {case['theme']}. A clean surface is not the same thing as a clean trail.",
        "We pin the actors, the accounts and the clock to the board before we name a suspect.",
        "Truth, patience, patterns. The case opens one panel at a time.",
    ]
    opening_replies = [
        "Then we read the records before we read the room.",
        "Follow the money, but keep the innocent in frame.",
        "A link is a lead. Evidence is what survives the second question.",
        "Good. Let the graph do the talking.",
    ]
    closing_text = {
        "EXCELLENT": ["The trail holds. The supported conclusion can stand without borrowing certainty.", "The records separate control from proximity, and the protected actors stay protected.", "Case closed. The file says what the evidence can carry—and no more."],
        "PARTIAL": ["The pattern points somewhere useful, but one edge of the trail is still wet.", "We keep the unresolved link visible instead of turning a hunch into a verdict.", "The case pauses here. A good detective leaves a clean next question."],
        "FAILED": ["The board rejects the conclusion. A neat story is not a substitute for a connected trail.", "No innocent actor gets promoted to culprit just because the clock is impatient.", "The file stays open. Start again, preserve the evidence, and follow the pattern."],
    }
    closing_replies = {
        "EXCELLENT": ["Bounded confidence is still confidence.", "That is the difference between nearby and responsible.", "Stamp it, archive it, and keep the receipt."],
        "PARTIAL": ["Leave the uncertainty where the next question can find it.", "A lead is not a license to overstate it.", "The rain can wait. The record will still be there."],
        "FAILED": ["The board is allowed to say not yet.", "Protecting the innocent is part of solving the case.", "No rewrite. No shortcut. One more careful pass."],
    }
    opening_panels = [_panel(case, "OPEN", None, i, source, opening_beats[i - 1], opening_replies[i - 1]) for i, source in enumerate(case["opening"], 1)]
    variants: dict[str, Any] = {}
    for variant, sources in case["closing"].items():
        variants[variant] = {"sequence_id": f"{case['case_id']}_CLOSING_{variant}", "transition_in": "film-burn", "transition_out": "fade", "panels": [_panel(case, "CLOSE", variant, i, source, closing_text[variant][i - 1], closing_replies[variant][i - 1]) for i, source in enumerate(sources, 1)]}
    return {
        "schema_version": "fga16-comic-v1",
        "case_id": case["case_id"],
        "code": case["code"],
        "title": case["title"],
        "characters": {"HERCULE": {"name": "Hercule Perrot", "voice": "detective"}, "PARTNER": {"name": "The case file", "voice": "witness"}},
        "music": {"enabled": True, "url": MUSIC_URL, "volume": 0.18, "loop": True},
        "voice": {"enabled": True, "language": "en-US", "rate": 1.0, "pitch": 1.0},
        "defaults": {"duration_ms": 5200, "transition": "fade", "effect": "still", "typewriter": {"chars_per_second": 38, "cursor": True}},
        "sequences": {"opening": {"sequence_id": f"{case['case_id']}_OPENING", "transition_in": "ink-wash", "transition_out": "fade", "panels": opening_panels}, "closing": {"variants": variants}},
    }


def build(*, write: bool) -> dict[str, Any]:
    if write:
        TARGET_ROOT.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for package_slug, case in CASES.items():
        script = _script(case) if write else None
        path = CASE_ROOT / package_slug / "narrative" / "comic.yaml"
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(yaml.safe_dump(script, sort_keys=False, allow_unicode=True), encoding="utf-8")
        written.append(str(path.relative_to(ROOT)))
    return {"schema_version": "fga16-comic-v1", "cases": len(written), "scripts": written, "written": write}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(json.dumps(build(write=args.write), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
