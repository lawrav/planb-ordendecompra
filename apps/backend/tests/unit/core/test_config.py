import pytest

from backend.core.config import AppConfig, DatabaseConfig


def test_url_is_built_from_individual_fields() -> None:
    config = DatabaseConfig(
        name="app", user="user", password="pass", host="db", port=5433
    )

    assert config.url == "postgresql+asyncpg://user:pass@db:5433/app"


def test_url_override_replaces_individual_fields() -> None:
    config = DatabaseConfig(
        url_override="postgresql://railway:secret@postgres.railway.internal:5432/railway"
    )

    assert (
        config.url
        == "postgresql+asyncpg://railway:secret@postgres.railway.internal:5432/railway"
    )


def test_url_override_adapts_legacy_postgres_scheme() -> None:
    config = DatabaseConfig(url_override="postgres://user:pass@db/app")

    assert config.url == "postgresql+asyncpg://user:pass@db/app"


def test_url_override_keeps_async_scheme_and_query_string() -> None:
    config = DatabaseConfig(
        url_override="postgresql+asyncpg://user:pass@db/app?application_name=app"
    )

    assert config.url == "postgresql+asyncpg://user:pass@db/app?application_name=app"


def test_app_prefers_database_url_over_db_fields(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://railway:secret@postgres.railway.internal:5432/railway",
    )
    monkeypatch.setenv("APP_DB__HOST", "ignored")

    settings = AppConfig()

    assert (
        settings.db.url
        == "postgresql+asyncpg://railway:secret@postgres.railway.internal:5432/railway"
    )


def test_app_uses_db_fields_without_database_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("APP_DB__HOST", "postgres")
    monkeypatch.setenv("APP_DB__PORT", "5433")
    monkeypatch.setenv("APP_DB__USER", "user")
    monkeypatch.setenv("APP_DB__PASSWORD", "pass")
    monkeypatch.setenv("APP_DB__NAME", "app")

    settings = AppConfig()

    assert settings.db.url == "postgresql+asyncpg://user:pass@postgres:5433/app"
