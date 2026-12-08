"""Offline backup and restore checks use only isolated synthetic workspaces."""

import json
import sqlite3

from fastapi.testclient import TestClient
import pytest

from app.core.config import Settings
from app.main import create_app
from scripts import storage_archive as archive


def test_synthetic_restart_backup_and_restore(tmp_path):
    settings = Settings(_env_file=None, data_dir=tmp_path / "source")
    with TestClient(create_app(settings)) as client:
        response = client.post(
            "/documents/upload",
            files={"file": ("synthetic.txt", b"Staff must submit receipts within 10 days.")},
            data={"title": "Synthetic travel policy"},
        )
        assert response.status_code == 201, response.text
        document_id = response.json()["document_id"]
    (settings.data_dir / "chroma").mkdir(exist_ok=True)
    (settings.data_dir / "chroma" / "synthetic-index-marker").write_bytes(b"synthetic index marker")
    backup_path = tmp_path / "snapshot"
    archive.backup(settings.data_dir, backup_path, settings)
    manifest, _ = archive.validate_archive(backup_path, settings)
    names = {row["path"] for row in manifest["files"]}
    assert "changelens.sqlite3" in names
    assert any(name.startswith("uploads/") for name in names)
    assert "chroma/synthetic-index-marker" in names

    restored = tmp_path / "restored"
    archive.restore(backup_path, restored, settings)
    assert (restored / "chroma" / "synthetic-index-marker").read_bytes() == b"synthetic index marker"
    with TestClient(create_app(Settings(_env_file=None, data_dir=restored))) as client:
        assert client.get("/health").json()["database"] == "ok"
        assert client.get(f"/documents/{document_id}").json()["title"] == "Synthetic travel policy"
    with pytest.raises(RuntimeError, match="must not exist"):
        archive.restore(backup_path, restored, settings)


def test_corrupt_or_incompatible_backup_is_rejected(tmp_path):
    settings = Settings(_env_file=None, data_dir=tmp_path / "source")
    with TestClient(create_app(settings)):
        pass
    backup_path = tmp_path / "snapshot"
    archive.backup(settings.data_dir, backup_path, settings)
    manifest_path = backup_path / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["files"][0]["path"] = "../outside.txt"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(RuntimeError, match="unsafe path"):
        archive.restore(backup_path, tmp_path / "rejected", settings)
    assert not (tmp_path / "rejected").exists()
    manifest["files"][0]["path"] = "changelens.sqlite3"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(RuntimeError, match="incompatible"):
        archive.validate_archive(backup_path, settings.model_copy(update={"chunk_tokens": 200}))
    (backup_path / "data" / "changelens.sqlite3").write_bytes(b"tampered")
    with pytest.raises(RuntimeError, match="checksum or size mismatch"):
        archive.restore(backup_path, tmp_path / "rejected", settings)


def test_active_state_refuses_operation_and_clears_its_lock(tmp_path, monkeypatch):
    state = tmp_path / "managed-processes.json"
    lock = tmp_path / "storage-operation.lock"
    state.write_text("active", encoding="utf-8")
    monkeypatch.setattr(archive, "STATE", state)
    monkeypatch.setattr(archive, "LOCK", lock)
    with pytest.raises(RuntimeError, match="Managed application state"):
        with archive.OperationLock():
            pass
    assert not lock.exists()


def test_sqlite_integrity_probe_closes_connection_before_directory_rename(tmp_path, monkeypatch):
    settings = Settings(_env_file=None, data_dir=tmp_path / "source")
    with TestClient(create_app(settings)):
        pass
    opened = []
    real_connect = sqlite3.connect

    def track_connect(*args, **kwargs):
        connection = real_connect(*args, **kwargs)
        opened.append(connection)
        return connection

    monkeypatch.setattr(archive.sqlite3, "connect", track_connect)
    assert archive.database_revision(settings.data_dir) == archive.SCHEMA_REVISION
    assert len(opened) == 1
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        opened[0].execute("SELECT 1")
    bad = tmp_path / "invalid"
    bad.mkdir()
    (bad / "changelens.sqlite3").write_bytes(b"not a database")
    with pytest.raises(sqlite3.DatabaseError):
        archive.database_revision(bad)
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        opened[1].execute("SELECT 1")
