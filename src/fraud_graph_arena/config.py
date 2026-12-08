from __future__ import annotations

from enum import StrEnum
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class RuntimeRole(StrEnum):
    WEB = "WEB"
    MAINTENANCE = "MAINTENANCE"
    EVALUATOR = "EVALUATOR"
    MIGRATE = "MIGRATE"


class Settings(BaseSettings):
    """Typed operational configuration.

    Gameplay rules deliberately do not live here. Settings choose runtime wiring and
    environment-specific adapters; they do not redefine case or round semantics.
    """

    model_config = SettingsConfigDict(
        env_prefix="FGA_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="forbid",
    )

    app_name: str = "Fraud Graph Arena"
    environment: Literal["development", "test", "production"] = "development"
    runtime_role: RuntimeRole = RuntimeRole.WEB
    api_prefix: str = "/api/v1"
    build_version: str = "0.1.0"
    contract_version: str = "v1"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    host: str = "0.0.0.0"
    port: int = 8000

    round_repository: Literal["memory", "sqlite", "lakebase"] = "sqlite"
    sqlite_path: Path = Path(".fga/fga.sqlite3")
    lakebase_url: str = ""
    lakebase_genie_schema: str = "fga_genie"
    frontend_dist: Path = Path("apps/web/dist")
    observability_enabled: bool = True
    instrumentation_config: Path = Path("contracts/observability/fga18-instrumentation.json")
    require_player_identity: bool = False
    databricks_genie_profile: str = ""
    databricks_genie_space_id: str = ""
    databricks_genie_cli: str = "databricks"
    databricks_genie_host: str = ""
    databricks_genie_access_token: str = ""
    databricks_genie_client_id: str = ""
    databricks_genie_client_secret: str = ""
    databricks_genie_allowed_tables: list[str] = Field(default_factory=lambda: ["fraud_case_records", "fraud_relationships", "fraud_record_attributes", "fga_genie.fraud_case_records", "fga_genie.fraud_relationships", "fga_genie.fraud_record_attributes", "genie_records", "genie_relationships", "genie_publications", "fga.genie_records", "fga.genie_relationships", "fga.genie_publications"])
    databricks_genie_request_timeout_seconds: float = 30.0
    databricks_genie_conversation_timeout_seconds: float = 120.0

    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    @model_validator(mode="after")
    def validate_production_safety(self) -> "Settings":
        if self.environment == "production":
            if self.round_repository != "lakebase":
                raise ValueError("production requires the Lakebase round repository")
            if "*" in self.allowed_origins:
                raise ValueError("production CORS origins must be explicit")
        if self.round_repository == "lakebase" and not self.lakebase_url:
            raise ValueError("lakebase requires FGA_LAKEBASE_URL")
        if not self.api_prefix.startswith("/"):
            raise ValueError("api_prefix must begin with '/'")
        return self
