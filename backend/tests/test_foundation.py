import logging

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import select, text
from sqlalchemy.exc import OperationalError

from app.core.config import PROJECT_ROOT, Settings
from app.core.logging import configure_logging
from app.database.connection import SCHEMA_REVISION, SchemaState
from app.main import create_app


@pytest.fixture
def settings(tmp_path, monkeypatch):
    # Never read the developer's .env or create a production database.
    for name in ("CHANGELENS_DATA_DIR", "CHANGELENS_LOG_LEVEL", "CHANGELENS_CORS_ORIGINS"):
        monkeypatch.delenv(name, raising=False)
    return Settings(_env_file=None, data_dir=tmp_path / "data")


def test_health_and_database_initialization(settings):
    app = create_app(settings)
    assert not settings.database_path.exists()
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "database": "ok", "service": "ChangeLens AI", "version": "0.1.0"}
        assert settings.database_path.exists()
        with app.state.engine.connect() as connection:
            assert connection.execute(text("PRAGMA foreign_keys")).scalar_one() == 1
        with app.state.session_factory() as session:
            state = session.get(SchemaState, 1)
            assert state.revision == SCHEMA_REVISION
            assert state.created_at is not None


def test_initialization_is_idempotent_and_persists(settings):
    for _ in range(2):
        app = create_app(settings)
        with TestClient(app):
            with app.state.session_factory() as session:
                assert len(session.scalars(select(SchemaState)).all()) == 1


def test_session_rollback(settings):
    app = create_app(settings)
    with TestClient(app):
        with pytest.raises(RuntimeError):
            with app.state.session_factory.begin() as session:
                session.add(SchemaState(id=2, revision=1))
                session.flush()
                raise RuntimeError("rollback")
        with app.state.session_factory() as session:
            assert session.get(SchemaState, 2) is None


def test_database_failure_returns_503_without_details(settings, monkeypatch):
    def fail(_engine):
        raise OperationalError("secret SQL", {}, Exception("private path"))
    with TestClient(create_app(settings)) as client:
        monkeypatch.setattr("app.api.health.database_is_ready", fail)
        response = client.get("/health")
        assert response.status_code == 503
        assert response.json()["database"] == "unavailable"
        assert "secret" not in response.text and "private" not in response.text


def test_bad_schema_fails_startup(settings):
    app = create_app(settings)
    with TestClient(app):
        with app.state.session_factory.begin() as session:
            session.get(SchemaState, 1).revision = 99
    with pytest.raises(RuntimeError, match="Unsupported database"):
        with TestClient(create_app(settings)):
            pass


def test_cors_and_error_contract(settings):
    with TestClient(create_app(settings)) as client:
        allowed = client.get("/health", headers={"Origin": "http://localhost:5173"})
        assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
        denied = client.get("/health", headers={"Origin": "https://example.com"})
        assert "access-control-allow-origin" not in denied.headers
        missing = client.get("/missing")
        assert missing.status_code == 404
        assert missing.json()["error"]["code"] == "http_404"
        assert client.post("/health").status_code == 405
        schema = client.get("/openapi.json").json()
        assert "503" in schema["paths"]["/health"]["get"]["responses"]
        assert client.get("/docs").status_code == 200


def test_config_environment_precedence(settings, tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("CHANGELENS_LOG_LEVEL=WARNING\n", encoding="utf-8")
    monkeypatch.setenv("CHANGELENS_LOG_LEVEL", "ERROR")
    assert Settings(_env_file=env).log_level == "ERROR"
    assert Settings(_env_file=None, data_dir="data").data_dir == PROJECT_ROOT / "data"


@pytest.mark.parametrize("origin", ["*", "https://example.com", "http://localhost:5173/path", "http://user@localhost:5173"])
def test_reject_unsafe_cors(settings, origin):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, cors_origins=[origin])


def test_invalid_log_level(settings):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, log_level="SECRET")


def test_logging_is_idempotent():
    configure_logging("INFO")
    count = len(logging.getLogger("changelens").handlers)
    configure_logging("WARNING")
    assert len(logging.getLogger("changelens").handlers) == count
    assert logging.getLogger("changelens").level == logging.WARNING
