"""Centralised application configuration for KCCPI."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    field_validator,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

LogLevel = Literal[
    "DEBUG",
    "INFO",
    "WARNING",
    "ERROR",
    "CRITICAL",
]


class Settings(BaseModel):
    """Validated, immutable application settings."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
        hide_input_in_errors=True,
        validate_default=True,
    )

    data_root: Path = PROJECT_ROOT / "data"
    artifact_root: Path = PROJECT_ROOT / "artifacts"

    log_level: LogLevel = "INFO"

    n_jobs: int = Field(
        default=2,
        ge=1,
        le=4,
        description="Configured CPU threads per training job.",
    )

    timezone: Literal["Asia/Kolkata"] = "Asia/Kolkata"

    random_seed: int = Field(
        default=42,
        ge=0,
        le=2**32 - 1,
    )

    data_gov_in_api_key: SecretStr | None = Field(
        default=None,
        repr=False,
        exclude=True,
    )

    weather_api_key: SecretStr | None = Field(
        default=None,
        repr=False,
        exclude=True,
    )

    @field_validator("data_root", "artifact_root", mode="before")
    @classmethod
    def resolve_directory(cls, value: str | Path) -> Path:
        """Resolve relative paths against the repository root."""
        # Pydantic field_validator wraps ValueError (not TypeError) as ValidationError.
        if not isinstance(value, (str, Path)):
            raise ValueError("Directory must be a string or Path.")  # noqa: TRY004

        if isinstance(value, str) and not value.strip():
            raise ValueError("Directory path cannot be empty.")

        path = Path(value).expanduser()

        if not path.is_absolute():
            path = PROJECT_ROOT / path

        return path.resolve()

    @field_validator("log_level", mode="before")
    @classmethod
    def normalise_log_level(cls, value: str) -> str:
        """Normalise supported logging levels."""
        # Pydantic field_validator wraps ValueError (not TypeError) as ValidationError.
        if not isinstance(value, str):
            raise ValueError("Log level must be a string.")  # noqa: TRY004

        return value.strip().upper()

    @field_validator("n_jobs", "random_seed", mode="before")
    @classmethod
    def validate_integer(cls, value: object) -> int:
        """Accept integers and integer-valued environment strings."""
        # Pydantic field_validator wraps ValueError (not TypeError) as ValidationError.
        if isinstance(value, bool):
            raise ValueError("Boolean values are not valid integers.")  # noqa: TRY004

        if isinstance(value, int):
            return value

        if isinstance(value, str):
            try:
                return int(value.strip())
            except ValueError:
                raise ValueError("Configuration value must be an integer.") from None

        raise ValueError("Configuration value must be an integer.")

    @field_validator(
        "data_gov_in_api_key",
        "weather_api_key",
        mode="before",
    )
    @classmethod
    def normalise_optional_secret(
        cls,
        value: str | SecretStr | None,
    ) -> str | SecretStr | None:
        """Treat empty optional credentials as unconfigured."""
        if isinstance(value, str) and not value.strip():
            return None

        return value


_ENVIRONMENT_FIELDS = {
    "KCCPI_DATA_ROOT": "data_root",
    "KCCPI_ARTIFACT_ROOT": "artifact_root",
    "KCCPI_LOG_LEVEL": "log_level",
    "KCCPI_N_JOBS": "n_jobs",
    "KCCPI_TIMEZONE": "timezone",
    "KCCPI_RANDOM_SEED": "random_seed",
    "KCCPI_DATA_GOV_IN_API_KEY": "data_gov_in_api_key",
    "KCCPI_WEATHER_API_KEY": "weather_api_key",
}


def get_settings() -> Settings:
    """Load and validate settings from the process environment.

    Explicit environment variables override application defaults.

    This function does not load dotenv files, create directories,
    configure logging, modify environment variables, access external
    services, or initialise machine learning models.
    """
    overrides = {
        field_name: os.environ[environment_name]
        for environment_name, field_name in _ENVIRONMENT_FIELDS.items()
        if environment_name in os.environ
    }

    return Settings.model_validate(overrides)
