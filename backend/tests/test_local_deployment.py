"""The local production host must keep browser paths separate from API paths."""

from fastapi.testclient import TestClient
import pytest

from app.core.config import Settings
from app.main import create_app, create_local_app


def test_local_host_serves_spa_assets_and_prefixed_api(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html><title>ChangeLens AI</title></html>", encoding="utf-8")
    (dist / "assets" / "app.js").write_text("console.log('built')", encoding="utf-8")
    settings = Settings(_env_file=None, data_dir=tmp_path / "data")
    with TestClient(create_local_app(settings, frontend_dist=dist)) as client:
        for path in ("/", "/documents", "/documents/example", "/reports/example", "/settings"):
            response = client.get(path)
            assert response.status_code == 200
            assert "ChangeLens AI" in response.text
            assert response.headers["content-type"].startswith("text/html")
        assert client.get("/assets/app.js").text == "console.log('built')"
        assert client.get("/health").json()["database"] == "ok"
        assert client.get("/api/health").json()["status"] == "ok"
        assert isinstance(client.get("/api/documents").json(), list)
        for path in ("/api/missing", "/api", "/assets/missing.js", "/missing.js"):
            assert client.get(path).status_code == 404


def test_local_host_requires_build_and_leaves_development_routes_unchanged(tmp_path):
    settings = Settings(_env_file=None, data_dir=tmp_path / "data")
    with pytest.raises(RuntimeError, match="Production frontend build is missing"):
        create_local_app(settings, frontend_dist=tmp_path / "absent")
    # FastAPI can keep included routers as lazy _IncludedRouter objects until
    # startup; exercise the public HTTP contract instead of router internals.
    with TestClient(create_app(settings)) as client:
        documents = client.get("/documents")
        assert documents.status_code == 200
        assert documents.json() == []
        assert documents.headers["content-type"].startswith("application/json")
        assert client.get("/api/documents").status_code == 404
