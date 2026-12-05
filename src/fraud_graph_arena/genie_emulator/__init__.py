"""Deterministic, local substitute for the small Genie subset used by FGA."""

from .emulator import GenieEmulatorResponse, LocalGenieEmulator

__all__ = ["GenieEmulatorResponse", "LocalGenieEmulator"]
