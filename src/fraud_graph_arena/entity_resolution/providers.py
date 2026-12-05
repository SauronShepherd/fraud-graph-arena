from __future__ import annotations

from importlib import import_module
from importlib.util import find_spec
from pathlib import Path
import shutil
from typing import Any, Callable, Iterable

from fraud_graph_arena.providers import ProviderStatus, ProviderUnavailableError

from .engine import EntityResolutionEngine


ZinggRunner = Callable[..., Iterable[dict[str, Any]]]


class PrecomputedEntityResolutionProvider:
    """Adapter that preserves the current published-artifact behaviour."""

    def __init__(self, engine: EntityResolutionEngine) -> None:
        self._engine = engine

    def analyze(self, records: Iterable[dict[str, Any]], precomputed_candidates: Iterable[dict[str, Any]], **kwargs: Any):
        candidates = tuple(precomputed_candidates)
        if candidates:
            return self._engine.analyze_precomputed(candidates, **kwargs)
        return self._engine.analyze(records, **kwargs)


class LocalZinggProvider:
    """Optional local Zingg boundary.

    Zingg's Python integration is intentionally supplied as a runner hook. The
    hook owns the version-specific Zingg CLI/PySpark setup and returns only
    player-safe candidate rows for the FGA normalizer.
    """

    def __init__(
        self,
        *,
        engine: EntityResolutionEngine,
        runner_path: str | None,
        work_dir: Path,
        runner: ZinggRunner | None = None,
    ) -> None:
        self._engine = engine
        self._runner_path = runner_path
        self._work_dir = work_dir
        self._runner = runner

    def status(self) -> ProviderStatus:
        missing: list[str] = []
        if find_spec("pyspark") is None:
            missing.append("pyspark")
        if find_spec("zingg") is None:
            missing.append("zingg")
        if shutil.which("zingg") is None:
            missing.append("zingg-cli")
        if self._runner is None and not self._runner_path:
            missing.append("FGA_ZINGG_RUNNER")
        if missing:
            return ProviderStatus(
                "ZINGG_LOCAL",
                False,
                "Missing local requirements: " + ", ".join(dict.fromkeys(missing)),
                ("CANDIDATE_GENERATION", "IDENTITY_REVIEW"),
            )
        return ProviderStatus(
            "ZINGG_LOCAL",
            True,
            capabilities=("CANDIDATE_GENERATION", "IDENTITY_REVIEW"),
        )

    def analyze(self, records: Iterable[dict[str, Any]], precomputed_candidates: Iterable[dict[str, Any]], **kwargs: Any):
        runner = self._runner or self._load_runner()
        if runner is None:
            raise ProviderUnavailableError(
                "The REAL Zingg provider requires FGA_ZINGG_RUNNER=package.module:function "
                "for the pinned local Zingg CLI/PySpark integration."
            )
        self._work_dir.mkdir(parents=True, exist_ok=True)
        raw_candidates = runner(
            records=tuple(records),
            work_dir=self._work_dir,
            **kwargs,
        )
        return self._engine.analyze_external_candidates(raw_candidates, **kwargs)

    def _load_runner(self) -> ZinggRunner | None:
        if not self._runner_path:
            return None
        if ":" not in self._runner_path:
            raise ProviderUnavailableError("FGA_ZINGG_RUNNER must use the package.module:function format.")
        module_name, function_name = self._runner_path.split(":", 1)
        try:
            runner = getattr(import_module(module_name), function_name)
        except (ImportError, AttributeError) as error:
            raise ProviderUnavailableError(f"Unable to load the configured Zingg runner: {self._runner_path}") from error
        if not callable(runner):
            raise ProviderUnavailableError(f"The configured Zingg runner is not callable: {self._runner_path}")
        return runner
