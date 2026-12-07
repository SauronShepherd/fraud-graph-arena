from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import yaml

from tools.audio_tagger.cli import aggregate_instrument_segments
from tools.audio_tagger.cli import _load_yaml, _membership


ROOT = Path(__file__).parents[2]


def test_instrument_time_percentages_union_overlapping_segments() -> None:
    memberships, percentages = aggregate_instrument_segments(
        [
            {"instrument": "piano", "start_s": 0, "end_s": 4, "confidence": 0.9},
            {"instrument": "piano", "start_s": 3, "end_s": 8, "confidence": 0.8},
            {"instrument": "drums", "start_s": 0, "end_s": 2, "confidence": 0.2},
        ],
        10,
    )

    assert memberships == {"piano": 0.8}
    assert percentages == {"piano": 80.0}


def test_instrument_time_percentages_clip_to_duration() -> None:
    memberships, percentages = aggregate_instrument_segments(
        [{"instrument": "strings", "start_s": -2, "end_s": 20, "confidence": 1}],
        10,
    )

    assert memberships == {"strings": 1.0}
    assert percentages == {"strings": 100.0}


def test_declared_tempo_ramps_have_expected_monotonicity() -> None:
    rules = _load_yaml(ROOT / "config/audio/tagging_rules.yaml")["rules"]
    template = {
        "descriptors": {"tempo_bpm": 80, "mode": "major", "normalized": {"energy": 0.5}},
        "features": {"arousal": 0.5, "valence": 0.5, "tension": 0.5, "focus": 0.5},
    }
    slow_values = []
    fast_values = []
    for tempo in (80, 100, 120):
        song = deepcopy(template)
        song["descriptors"]["tempo_bpm"] = tempo
        slow_values.append(_membership(rules["slow"], song))
        fast_values.append(_membership(rules["fast"], song))
    assert slow_values[0] >= slow_values[1] >= slow_values[2]
    assert fast_values[0] <= fast_values[1] <= fast_values[2]
