"""Offline, local-only data snapshots used by the PowerShell operator scripts."""

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import socket
import sqlite3
import stat
import sys
from datetime import datetime, timezone
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app import __version__  # noqa: E402
from app.core.config import Settings  # noqa: E402
from app.database.connection import SCHEMA_REVISION  # noqa: E402

LOCK = ROOT / ".cache" / "runtime" / "storage-operation.lock"
STATE = ROOT / ".cache" / "runtime" / "managed-processes.json"
FORMAT = 1


def require_stopped() -> None:
    if STATE.exists():
        raise RuntimeError("Managed application state exists; run stop_changelens.ps1 first")
    for port in (8000, 4173, 5173):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError as exc:
                raise RuntimeError(f"Local application port {port} is occupied; stop that service first") from exc


class OperationLock:
    def __enter__(self):
        LOCK.parent.mkdir(parents=True, exist_ok=True)
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            raise RuntimeError(f"Storage/startup operation lock exists at {LOCK}; inspect before retrying") from exc
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(str(os.getpid()))
        try:
            require_stopped()
        except Exception:
            LOCK.unlink(missing_ok=True)
            raise
        return self

    def __exit__(self, *_):
        LOCK.unlink(missing_ok=True)


def regular_files(root: Path) -> dict[str, Path]:
    result: dict[str, Path] = {}

    def visit(folder: Path) -> None:
        for child in folder.iterdir():
            info = child.lstat()
            if child.is_symlink() or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise RuntimeError(f"Refusing linked storage entry: {child}")
            if stat.S_ISDIR(info.st_mode):
                visit(child)
            elif stat.S_ISREG(info.st_mode):
                result[child.relative_to(root).as_posix()] = child
            else:
                raise RuntimeError(f"Refusing non-file storage entry: {child}")

    visit(root)
    return result


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def database_revision(root: Path) -> int:
    db = root / "changelens.sqlite3"
    if not db.is_file():
        raise RuntimeError("SQLite database is missing from the data snapshot")
    # sqlite3.Connection.__exit__ only ends a transaction; it does not close the
    # Windows file handle. A live handle prevents renaming the staging folder.
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as connection:
        if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise RuntimeError("SQLite integrity check failed")
        row = connection.execute("SELECT revision FROM schema_state WHERE id=1").fetchone()
        if not row:
            raise RuntimeError("SQLite schema marker is missing")
        return int(row[0])


def configuration(settings: Settings) -> dict:
    return {
        "application_version": __version__,
        "schema_revision": SCHEMA_REVISION,
        "embedding_model": settings.embedding_model_dir.name,
        "chunk_tokens": settings.chunk_tokens,
        "chunk_overlap": settings.chunk_overlap,
        "ollama_model": settings.ollama_model,
        "workspace": "local",
    }


def safe_relative(name: str) -> bool:
    path = PurePosixPath(name)
    return bool(name) and name == path.as_posix() and not name.startswith("/") and "\\" not in name and ":" not in name and all(
        part not in {"", ".", ".."} for part in path.parts
    )


def validate_archive(archive: Path, settings: Settings) -> tuple[dict, int]:
    manifest_path = archive / "manifest.json"
    data = archive / "data"
    if not manifest_path.is_file() or not data.is_dir():
        raise RuntimeError("Backup is missing manifest.json or data directory")
    if manifest_path.is_symlink() or data.is_symlink():
        raise RuntimeError("Backup contains a linked manifest or data directory")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("format_version") != FORMAT or manifest.get("configuration") != configuration(settings):
        raise RuntimeError("Backup format or application/model/chunk/schema configuration is incompatible")
    rows = manifest.get("files")
    if not isinstance(rows, list) or not rows:
        raise RuntimeError("Backup manifest has no files")
    actual = regular_files(data)
    seen: set[str] = set()
    total = 0
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str) or not safe_relative(row["path"]):
            raise RuntimeError("Backup manifest contains an unsafe path")
        name = row["path"]
        folded = name.casefold()
        if folded in seen or name not in actual:
            raise RuntimeError(f"Backup has duplicate or missing file: {name}")
        seen.add(folded)
        file = actual[name]
        size = file.stat().st_size
        if type(row.get("size")) is not int or size != row["size"] or digest(file) != row.get("sha256"):
            raise RuntimeError(f"Backup checksum or size mismatch: {name}")
        total += size
    if len(actual) != len(seen):
        raise RuntimeError("Backup contains unlisted files")
    if database_revision(data) != SCHEMA_REVISION:
        raise RuntimeError("Backup SQLite schema revision is incompatible")
    return manifest, total


def available_space(parent: Path, needed: int) -> None:
    if shutil.disk_usage(parent).free < needed + 64 * 1024 * 1024:
        raise RuntimeError("Not enough free disk space for a verified copy plus 64 MiB margin")


def create_stage(parent: Path, name: str, action: str) -> Path:
    stage = parent / f"{name}.{action}-partial-{uuid4().hex}"
    stage.mkdir(exist_ok=False)
    return stage


def backup(source: Path, destination: Path, settings: Settings) -> None:
    require_stopped()
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if (not source.is_dir() or destination.exists() or destination == source
            or source in destination.parents or settings.data_dir in destination.parents):
        raise RuntimeError("Source must be a directory and the new backup destination must be outside it")
    if database_revision(source) != SCHEMA_REVISION:
        raise RuntimeError("Current SQLite schema revision is incompatible with this backup tool")
    files = regular_files(source)
    if not files:
        raise RuntimeError("No application data files to back up")
    destination.parent.mkdir(parents=True, exist_ok=True)
    available_space(destination.parent, sum(p.stat().st_size for p in files.values()))
    stage = create_stage(destination.parent, destination.name, "backup")
    try:
        rows = []
        for name, file in sorted(files.items()):
            target = stage / "data" / Path(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            before = digest(file)
            shutil.copy2(file, target, follow_symlinks=False)
            if digest(file) != before or digest(target) != before:
                raise RuntimeError(f"Source changed or copy failed verification: {name}")
            rows.append({"path": name, "size": target.stat().st_size, "sha256": before})
        manifest = {
            "format_version": FORMAT, "created_utc": datetime.now(timezone.utc).isoformat(),
            "configuration": configuration(settings), "files": rows,
        }
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        validate_archive(stage, settings)
        require_stopped()
        stage.rename(destination)  # Fails if the final backup name appeared meanwhile.
    except Exception as exc:
        raise RuntimeError(f"Backup was not installed ({exc}); inspect partial copy at {stage}") from None
    print(f"Verified backup: {destination} ({len(rows)} files)")


def restore(archive: Path, destination: Path, settings: Settings) -> None:
    require_stopped()
    archive = archive.resolve(strict=True)
    destination = destination.resolve()
    if (destination.exists() or destination == archive or archive in destination.parents
            or settings.data_dir in destination.parents):
        raise RuntimeError("Restore destination must not exist or be inside the backup")
    manifest, total = validate_archive(archive, settings)
    destination.parent.mkdir(parents=True, exist_ok=True)
    available_space(destination.parent, total)
    stage = create_stage(destination.parent, destination.name, "restore")
    try:
        for row in manifest["files"]:
            source = archive / "data" / Path(row["path"])
            target = stage / Path(row["path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target, follow_symlinks=False)
            if digest(target) != row["sha256"]:
                raise RuntimeError(f"Restored file failed verification: {row['path']}")
        if database_revision(stage) != SCHEMA_REVISION:
            raise RuntimeError("Restored SQLite schema check failed")
        require_stopped()
        stage.rename(destination)  # Never replaces an existing data directory.
    except Exception as exc:
        raise RuntimeError(f"Restore was not installed ({exc}); inspect partial copy at {stage}") from None
    print(f"Verified restore: {destination} ({len(manifest['files'])} files)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    save = sub.add_parser("backup")
    save.add_argument("--destination", required=True, type=Path)
    save.add_argument("--data-dir", type=Path)
    load = sub.add_parser("restore")
    load.add_argument("--backup", required=True, type=Path)
    load.add_argument("--target-data-dir", type=Path)
    args = parser.parse_args()
    settings = Settings()
    with OperationLock():
        if args.command == "backup":
            backup(args.data_dir or settings.data_dir, args.destination, settings)
        else:
            restore(args.backup, args.target_data_dir or settings.data_dir, settings)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, sqlite3.Error, RuntimeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Storage operation refused: {exc}") from None
