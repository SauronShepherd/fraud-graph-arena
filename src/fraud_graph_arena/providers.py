from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Protocol, TypeVar


class ProviderMode(StrEnum):
    PRECOMPUTED = "PRECOMPUTED"
    REAL = "REAL"
    AUTO = "AUTO"


class ProviderBoundaryError(RuntimeError):
    """An optional provider cannot satisfy the requested operation."""


class ProviderUnavailableError(ProviderBoundaryError):
    """The provider or one of its local runtime dependencies is unavailable."""


class ProviderUnsupportedError(ProviderBoundaryError):
    """The provider is present but does not support this bounded operation."""


@dataclass(frozen=True, slots=True)
class ProviderStatus:
    name: str
    available: bool
    reason: str = ""
    capabilities: tuple[str, ...] = ()


class AnalyzableProvider(Protocol):
    def analyze(self, *args: Any, **kwargs: Any) -> Any: ...


ProviderT = TypeVar("ProviderT", bound=AnalyzableProvider)


class FallbackOnBoundary:
    """Use a real provider only when its local boundary is available."""

    def __init__(self, primary: ProviderT, fallback: ProviderT) -> None:
        self._primary = primary
        self._fallback = fallback

    def analyze(self, *args: Any, **kwargs: Any) -> Any:
        try:
            return self._primary.analyze(*args, **kwargs)
        except ProviderBoundaryError:
            return self._fallback.analyze(*args, **kwargs)


def select_provider(mode: ProviderMode, *, fallback: ProviderT, real: ProviderT) -> ProviderT:
    if mode == ProviderMode.PRECOMPUTED:
        return fallback
    if mode == ProviderMode.REAL:
        return real
    return FallbackOnBoundary(real, fallback)  # type: ignore[return-value]
