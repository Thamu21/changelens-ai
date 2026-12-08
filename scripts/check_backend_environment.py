"""Check the current Phase 2 environment before importing application routes."""

import importlib.metadata as metadata
import importlib.util
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {"python-multipart": "python_multipart", "pypdf": "pypdf", "python-docx": "docx", "lxml": "lxml"}


def normalized(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def read_lock(path: Path) -> dict[str, str]:
    entries = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = re.fullmatch(r"([^=\s]+)==([^\s]+) --hash=sha256:([0-9a-f]{64})", line)
        if not match:
            raise ValueError(f"Invalid version/hash entry in {path.name}")
        name, version, _ = match.groups()
        key = normalized(name)
        if key in entries:
            raise ValueError(f"Duplicate dependency in {path.name}: {name}")
        entries[key] = version
    if not entries:
        raise ValueError(f"Empty dependency lock: {path.name}")
    return entries


def check() -> list[str]:
    errors = []
    for name, module in REQUIRED.items():
        try:
            metadata.version(name)
        except metadata.PackageNotFoundError:
            errors.append(f"Missing installed package: {name}")
            continue
        if importlib.util.find_spec(module) is None:
            errors.append(f"Installed package has no importable module: {name} ({module})")
    try:
        metadata.version("multipart")
    except metadata.PackageNotFoundError:
        pass
    else:
        errors.append("The unrelated 'multipart' package is installed; review it before proceeding (do not confuse it with python-multipart).")
    lock = ROOT / "backend" / "requirements-ingestion.lock"
    if not lock.exists():
        errors.append("Missing backend/requirements-ingestion.lock; Phase 2 resolution has not completed.")
        return errors
    try:
        versions = read_lock(lock)
        baseline = read_lock(ROOT / "backend" / "requirements.lock")
    except ValueError as exc:
        errors.append(str(exc))
        return errors
    for name in REQUIRED:
        if normalized(name) not in versions:
            errors.append(f"Missing Phase 2 lock entry: {name}")
    for name, version in baseline.items():
        if versions.get(name) != version:
            errors.append(f"Phase 1 pin not preserved: {name}=={version}")
    for name, expected in versions.items():
        try:
            actual = metadata.version(name)
        except metadata.PackageNotFoundError:
            errors.append(f"Locked package is not installed: {name}=={expected}")
            continue
        if actual != expected:
            errors.append(f"Version mismatch: {name}, installed {actual}, locked {expected}")
    return errors


def main() -> None:
    print(f"Checking interpreter: {sys.executable}")
    errors = check()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit("Run: py -3.13 scripts/setup_backend.py --phase 2 --resolve\nStop if setup fails; do not run pytest until installation succeeds.")
    print("Phase 2 environment matches its hash-pinned lock; Phase 1 versions preserved.")


if __name__ == "__main__":
    main()
