from __future__ import annotations

from typing import Any, Protocol


class GraphAnalyticsProvider(Protocol):
    """Minimal seam for the local emulator and a future GraphFrames adapter."""

    def analyze(self, graph: dict[str, Any], request: dict[str, Any]) -> dict[str, Any]: ...
