"""Materialize only hash-pinned wheels already present in pip's HTTP cache."""

import argparse
import hashlib
from pathlib import Path
import re
import shutil
from zipfile import ZipFile, is_zipfile

from packaging.tags import parse_tag, sys_tags


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    return sha.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", required=True, type=Path)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    entries = []
    for line in args.lock.read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^ ]+) --hash=sha256:([0-9a-f]{64})", line)
            if not match:
                raise SystemExit(f"Unsupported lock entry: {line}")
            entries.append(match.groups())
    if not entries:
        raise SystemExit("Lock has no wheel entries")
    wanted = {sha for _, _, sha in entries}
    cached = {}
    for body in args.cache.rglob("*.body"):
        if body.stat().st_size > 1000:
            sha = digest(body)
            if sha in wanted:
                cached[sha] = body
    missing = [name for name, _, sha in entries if sha not in cached]
    if missing:
        raise SystemExit(f"Offline cache lacks {len(missing)} locked wheels: {', '.join(missing[:12])}. No download attempted.")
    if args.output.exists():
        raise SystemExit(f"Wheelhouse already exists: {args.output}; refusing overwrite")
    args.output.mkdir(parents=True)
    supported = set(sys_tags())
    for name, version, sha in entries:
        body = cached[sha]
        if not is_zipfile(body):
            raise SystemExit(f"Cached artifact is not a wheel: {name}")
        with ZipFile(body) as wheel:
            metadata_paths = [p for p in wheel.namelist() if p.endswith(".dist-info/WHEEL") and p.count("/") == 1]
            if len(metadata_paths) != 1:
                raise SystemExit(f"Cached wheel metadata is ambiguous: {name}")
            lines = wheel.read(metadata_paths[0]).decode("utf-8").splitlines()
            tags = [line.removeprefix("Tag: ") for line in lines if line.startswith("Tag: ")]
            selected = next((tag for tag in tags if parse_tag(tag) & supported), None)
            if not selected or not re.fullmatch(r"[A-Za-z0-9_.]+-[A-Za-z0-9_.]+-[A-Za-z0-9_.]+", selected):
                raise SystemExit(f"Cached wheel has no usable platform tag: {name}")
        filename = f"{re.sub(r'[-_.]+', '_', name)}-{version}-{selected}.whl"
        target = args.output / filename
        shutil.copyfile(body, target)
        if digest(target) != sha:
            raise SystemExit(f"Copied wheel hash differs from lock: {name}")
    print(f"Prepared {len(entries)} hash-verified offline wheels at {args.output}")


if __name__ == "__main__":
    main()
