"""Player-safe identity resolution for the FGA-09 investigation slice."""

from .engine import (
    FEATURE_CONFIG_VERSION,
    IDENTIFIER_VALIDATION_VERSION,
    IDENTITY_FEATURE_FIELDS,
    BLOCKING_VERSION,
    EntityResolutionEngine,
    ZinggEmulator,
    load_t02_identity_records,
)
from .models import (
    ExactIdentityMatch,
    IdentityCandidate,
    IdentityReview,
    ResolutionRun,
)
from .normalization import NORMALIZATION_VERSION, PLACEHOLDER_REGISTRY_VERSION
from .repository import InMemoryEntityResolutionRepository, SqliteEntityResolutionRepository
from .lakebase_repository import LakebaseEntityResolutionRepository
from .ports import ZinggProvider
from .service import EntityResolutionService

__all__ = [
    "EntityResolutionEngine",
    "ZinggEmulator",
    "ZinggProvider",
    "EntityResolutionService",
    "ExactIdentityMatch",
    "IdentityCandidate",
    "IdentityReview",
    "ResolutionRun",
    "InMemoryEntityResolutionRepository",
    "SqliteEntityResolutionRepository",
    "LakebaseEntityResolutionRepository",
    "NORMALIZATION_VERSION",
    "PLACEHOLDER_REGISTRY_VERSION",
    "FEATURE_CONFIG_VERSION",
    "IDENTIFIER_VALIDATION_VERSION",
    "IDENTITY_FEATURE_FIELDS",
    "BLOCKING_VERSION",
    "load_t02_identity_records",
]
