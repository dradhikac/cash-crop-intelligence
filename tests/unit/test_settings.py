"""Unit tests for validated KCCPI application settings."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from pydantic import ValidationError

from kccpi.settings import Settings, get_settings

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def isolated_settings_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Prevent local environment settings from affecting tests."""
    for name in tuple(os.environ):
        if name.startswith("KCCPI_"):
            monkeypatch.delenv(name, raising=False)


def test_settings_load_safe_defaults() -> None:
    settings = get_settings()

    assert isinstance(settings, Settings)
    assert settings.data_root == REPOSITORY_ROOT / "data"
    assert settings.artifact_root == REPOSITORY_ROOT / "artifacts"
    assert settings.log_level == "INFO"
    assert settings.n_jobs == 2
    assert settings.timezone == "Asia/Kolkata"
    assert settings.random_seed == 42
    assert settings.data_gov_in_api_key is None
    assert settings.weather_api_key is None


def test_settings_paths_use_path_objects() -> None:
    settings = get_settings()

    assert isinstance(settings.data_root, Path)
    assert isinstance(settings.artifact_root, Path)
    assert settings.data_root.is_absolute()
    assert settings.artifact_root.is_absolute()


def test_settings_environment_overrides_are_loaded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("KCCPI_N_JOBS", "4")
    monkeypatch.setenv("KCCPI_LOG_LEVEL", "debug")
    monkeypatch.setenv("KCCPI_RANDOM_SEED", "123")

    settings = get_settings()

    assert settings.n_jobs == 4
    assert settings.log_level == "DEBUG"
    assert settings.random_seed == 123


def test_settings_relative_paths_resolve_from_repository(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("KCCPI_DATA_ROOT", "custom_data")
    monkeypatch.setenv("KCCPI_ARTIFACT_ROOT", "custom_artifacts")

    settings = get_settings()

    assert settings.data_root == REPOSITORY_ROOT / "custom_data"
    assert settings.artifact_root == REPOSITORY_ROOT / "custom_artifacts"


def test_settings_absolute_paths_are_preserved(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    data_root = tmp_path / "data"
    artifact_root = tmp_path / "artifacts"

    monkeypatch.setenv("KCCPI_DATA_ROOT", str(data_root))
    monkeypatch.setenv("KCCPI_ARTIFACT_ROOT", str(artifact_root))

    settings = get_settings()

    assert settings.data_root == data_root.resolve()
    assert settings.artifact_root == artifact_root.resolve()


def test_settings_paths_are_independent_of_working_directory(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.chdir(tmp_path)

    settings = get_settings()

    assert settings.data_root == REPOSITORY_ROOT / "data"
    assert settings.artifact_root == REPOSITORY_ROOT / "artifacts"


def test_settings_loading_does_not_create_directories(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    data_root = tmp_path / "uncreated_data"
    artifact_root = tmp_path / "uncreated_artifacts"

    monkeypatch.setenv("KCCPI_DATA_ROOT", str(data_root))
    monkeypatch.setenv("KCCPI_ARTIFACT_ROOT", str(artifact_root))

    settings = get_settings()

    assert settings.data_root == data_root.resolve()
    assert settings.artifact_root == artifact_root.resolve()
    assert not data_root.exists()
    assert not artifact_root.exists()


@pytest.mark.parametrize("n_jobs", [1, 2, 3, 4])
def test_settings_accept_valid_cpu_thread_counts(
    monkeypatch: pytest.MonkeyPatch,
    n_jobs: int,
) -> None:
    monkeypatch.setenv("KCCPI_N_JOBS", str(n_jobs))

    assert get_settings().n_jobs == n_jobs


@pytest.mark.parametrize(
    "invalid_value",
    ["0", "-1", "5", "999", "2.5", "invalid", "", "true"],
)
def test_settings_reject_invalid_cpu_thread_counts(
    monkeypatch: pytest.MonkeyPatch,
    invalid_value: str,
) -> None:
    monkeypatch.setenv("KCCPI_N_JOBS", invalid_value)

    with pytest.raises(ValidationError) as exc_info:
        get_settings()

    assert any(error["loc"] == ("n_jobs",) for error in exc_info.value.errors())


@pytest.mark.parametrize("invalid_value", [True, False, 2.5])
def test_settings_reject_non_integer_thread_types(
    invalid_value: object,
) -> None:
    with pytest.raises(ValidationError):
        Settings.model_validate({"n_jobs": invalid_value})


@pytest.mark.parametrize(
    ("environment_value", "expected_level"),
    [
        ("debug", "DEBUG"),
        ("info", "INFO"),
        ("warning", "WARNING"),
        ("error", "ERROR"),
        ("critical", "CRITICAL"),
    ],
)
def test_settings_normalise_supported_log_levels(
    monkeypatch: pytest.MonkeyPatch,
    environment_value: str,
    expected_level: str,
) -> None:
    monkeypatch.setenv("KCCPI_LOG_LEVEL", environment_value)

    assert get_settings().log_level == expected_level


def test_settings_reject_invalid_log_level(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("KCCPI_LOG_LEVEL", "INVALID")

    with pytest.raises(ValidationError) as exc_info:
        get_settings()

    assert any(error["loc"] == ("log_level",) for error in exc_info.value.errors())


@pytest.mark.parametrize(
    "invalid_timezone",
    ["UTC", "Europe/London", "Invalid/Timezone", ""],
)
def test_settings_reject_incompatible_timezones(
    monkeypatch: pytest.MonkeyPatch,
    invalid_timezone: str,
) -> None:
    monkeypatch.setenv("KCCPI_TIMEZONE", invalid_timezone)

    with pytest.raises(ValidationError) as exc_info:
        get_settings()

    assert any(error["loc"] == ("timezone",) for error in exc_info.value.errors())


@pytest.mark.parametrize(
    "invalid_seed",
    ["-1", "4294967296", "1.5", "invalid"],
)
def test_settings_reject_invalid_random_seeds(
    monkeypatch: pytest.MonkeyPatch,
    invalid_seed: str,
) -> None:
    monkeypatch.setenv("KCCPI_RANDOM_SEED", invalid_seed)

    with pytest.raises(ValidationError) as exc_info:
        get_settings()

    assert any(error["loc"] == ("random_seed",) for error in exc_info.value.errors())


@pytest.mark.parametrize(
    "environment_name",
    ["KCCPI_DATA_ROOT", "KCCPI_ARTIFACT_ROOT"],
)
def test_settings_reject_empty_directory_paths(
    monkeypatch: pytest.MonkeyPatch,
    environment_name: str,
) -> None:
    monkeypatch.setenv(environment_name, "")

    with pytest.raises(ValidationError):
        get_settings()


def test_settings_empty_credentials_are_unconfigured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("KCCPI_DATA_GOV_IN_API_KEY", "")
    monkeypatch.setenv("KCCPI_WEATHER_API_KEY", "   ")

    settings = get_settings()

    assert settings.data_gov_in_api_key is None
    assert settings.weather_api_key is None


def test_settings_credentials_are_protected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    data_secret = "synthetic-data-test-secret"
    weather_secret = "synthetic-weather-test-secret"

    monkeypatch.setenv("KCCPI_DATA_GOV_IN_API_KEY", data_secret)
    monkeypatch.setenv("KCCPI_WEATHER_API_KEY", weather_secret)

    settings = get_settings()

    assert settings.data_gov_in_api_key is not None
    assert settings.weather_api_key is not None

    assert settings.data_gov_in_api_key.get_secret_value() == data_secret
    assert settings.weather_api_key.get_secret_value() == weather_secret

    for secret in (data_secret, weather_secret):
        assert secret not in repr(settings)
        assert secret not in str(settings)
        assert secret not in settings.model_dump_json()

    exported = settings.model_dump()

    assert "data_gov_in_api_key" not in exported
    assert "weather_api_key" not in exported


def test_settings_are_immutable() -> None:
    settings = get_settings()

    with pytest.raises(ValidationError):
        setattr(settings, "n_jobs", 4)

    assert settings.n_jobs == 2


def test_settings_reflect_current_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first_settings = get_settings()

    monkeypatch.setenv("KCCPI_N_JOBS", "3")

    second_settings = get_settings()

    assert first_settings.n_jobs == 2
    assert second_settings.n_jobs == 3
