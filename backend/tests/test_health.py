import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_versioned_health() -> None:
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "pacucoa-readiness-api",
        "version": "0.1.0",
    }


def test_database_health_reports_unavailable_without_leaking_details(monkeypatch: pytest.MonkeyPatch) -> None:
    from sqlalchemy.exc import OperationalError
    from app.main import database_health

    def fail_connect():
        raise OperationalError("SELECT 1", {}, Exception("private database details"))

    monkeypatch.setattr("app.main.engine.connect", fail_connect)
    result = database_health()
    assert result.status_code == 503
    assert "private database details" not in result.body.decode()
