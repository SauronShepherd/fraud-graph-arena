"""Optional local instrument detector boundary.

The repository deliberately ships no model weights.  A reviewed CPU/ONNX
detector may write ``instrument_segments.yaml`` using this contract.  Until a
permissively licensed model and fixed checksum are approved, the tagger emits
``not_available`` instead of fabricating percentages from spectral heuristics.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InstrumentModelSpec:
    model_id: str
    model_sha256: str
    license: str
    weights_mb: float
    cpu_only: bool = True


NO_MODEL_SPEC = InstrumentModelSpec(
    model_id="none",
    model_sha256="",
    license="not applicable: no weights shipped",
    weights_mb=0.0,
)


def unavailable_reason() -> str:
    return (
        "No instrument model is bundled. A future approved local CPU/ONNX "
        "classifier must provide time segments, a license and a SHA-256 "
        "before percentages are published."
    )
