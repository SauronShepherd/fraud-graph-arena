"""Deterministic local fast path for the small safe Genie subset used by FGA."""

from .emulator import (
    FAST_PATH_RULE_VERSION,
    LIVE_GENIE_REQUIRED,
    LOCAL_FAST_PATH,
    REFUSED_PROTECTED_DATA,
    GenieEmulatorResponse,
    GenieFastPathDecision,
    GenieIntent,
    LocalGenieEmulator,
)

__all__ = [
    "FAST_PATH_RULE_VERSION",
    "LIVE_GENIE_REQUIRED",
    "LOCAL_FAST_PATH",
    "REFUSED_PROTECTED_DATA",
    "GenieEmulatorResponse",
    "GenieFastPathDecision",
    "GenieIntent",
    "LocalGenieEmulator",
]
