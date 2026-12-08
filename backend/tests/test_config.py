import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_parse_allowed_origins() -> None:
    settings = Settings(
        app_secret_key="s" * 40,
        database_url="mysql+pymysql://u:p@localhost:3306/db",
        cors_origins="http://localhost:5173, https://example.test",
    )
    assert settings.allowed_origins == ["http://localhost:5173", "https://example.test"]


def test_settings_reject_short_or_placeholder_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(
            app_secret_key="short",
            database_url="mysql+pymysql://u:p@localhost:3306/db",
        )


def test_settings_require_database_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_secret_key="s" * 40)
