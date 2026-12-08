"""Resolve first, then install an audited CPU-only, baseline-constrained lock."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from check_backend_environment import normalized, read_lock
from check_resources import require_resources

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "backend/requirements-retrieval.lock"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["resolve", "install", "check"])
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 13) or sys.platform != "win32":
        raise SystemExit("Use the existing CPython 3.13 Windows environment.")
    python = ROOT / ".venv/Scripts/python.exe"
    if Path(sys.executable).resolve() != python.resolve():
        raise SystemExit("Run this script using .venv\\Scripts\\python.exe so checks use the project environment.")
    env = os.environ.copy()
    cache = ROOT / ".cache"
    (cache / "tmp").mkdir(parents=True, exist_ok=True)
    env.update(PIP_CACHE_DIR=str(cache / "pip"), TEMP=str(cache / "tmp"), TMP=str(cache / "tmp"))

    def run(*arguments):
        subprocess.run([str(python), "-m", "pip", *arguments], cwd=ROOT, env=env, check=True)

    baseline = read_lock(ROOT / "backend/requirements-ingestion.lock")
    if args.action == "resolve":
        require_resources()
        if env.get("PIP_NO_INDEX", "").lower() in {"1", "true", "yes", "on"}:
            raise SystemExit("Package index access is disabled here. Use normal PowerShell; do not change managed settings.")
        print("Planning estimate: 0.4–1 GiB package downloads, 2–4 GiB installed/cache footprint; model separately about 90 MB. Resolver may fetch wheels but does not install.", flush=True)
        cpu_report = cache / "cpu-torch-resolution.json"
        run("install", "--dry-run", "--ignore-installed", "--no-deps", "--only-binary=:all:",
            "--index-url", "https://download.pytorch.org/whl/cpu", "--retries", "0", "--timeout", "30",
            "--report", str(cpu_report), "torch>=2.6,<3")
        cpu = json.loads(cpu_report.read_text(encoding="utf-8"))["install"][0]
        url = cpu["download_info"]["url"]
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or parsed.hostname not in {"download.pytorch.org", "download-r2.pytorch.org"}
                or "+cpu" not in cpu["metadata"]["version"] or "cp313-cp313-win_amd64.whl" not in unquote(url)):
            raise SystemExit("Resolver did not select an official Windows CPython 3.13 CPU wheel.")
        report = cache / "phase3-resolution.json"
        run("install", "--dry-run", "--ignore-installed", "--only-binary=:all:", "--retries", "0", "--timeout", "30",
            "--report", str(report), "-r", "backend/requirements-retrieval.in", f"torch @ {url}")
        items = json.loads(report.read_text(encoding="utf-8"))["install"]
        versions = {normalized(item["metadata"]["name"]): item["metadata"]["version"] for item in items}
        for name, version in baseline.items():
            if versions.get(name) != version:
                raise SystemExit(f"Baseline changed: {name}. Stop; do not loosen constraints.")
        if any(name.startswith(("nvidia-", "cuda-", "triton")) or name in {"torchvision", "torchaudio"} for name in versions):
            raise SystemExit("Unexpected GPU/audio/vision dependency; review rather than install.")
        if versions.get("torch") != cpu["metadata"]["version"]:
            raise SystemExit("CPU torch candidate changed during combined resolution")
        entries = [f"{x['metadata']['name']}=={x['metadata']['version']} --hash=sha256:{x['download_info']['archive_info']['hashes']['sha256']}" for x in items]
        LOCK.write_text("# CPython 3.13 Windows x64; CPU torch only. Baseline pins preserved.\n" + "\n".join(sorted(entries, key=str.lower)) + "\n", encoding="utf-8")
        (ROOT / "backend/torch-wheel.lock.json").write_text(json.dumps(cpu["download_info"], indent=2) + "\n", encoding="utf-8")
        print(f"Resolved {len(entries)} compatible wheel artifacts. No packages installed. Next: install.")
    else:
        if not LOCK.exists():
            raise SystemExit("Resolve first; the Phase 3 lock does not exist.")
        versions = read_lock(LOCK)
        if any(versions.get(n) != v for n, v in baseline.items()):
            raise SystemExit("Phase 3 lock violates baseline pins")
        if any(name.startswith(("nvidia-", "cuda-", "triton")) or name in {"torchvision", "torchaudio"} for name in versions):
            raise SystemExit("Unexpected GPU/audio/vision package in lock")
        if "+cpu" not in versions.get("torch", ""):
            raise SystemExit("CPU torch pin missing from lock")
        if args.action == "install":
            require_resources()
            wheel = json.loads((ROOT / "backend/torch-wheel.lock.json").read_text(encoding="utf-8"))
            # One exact wheel link, not an extra package index with competing names.
            run("install", "--require-hashes", "--only-binary=:all:", "--find-links", wheel["url"], "-r", str(LOCK))
            run("check")
        import importlib.metadata as metadata
        for name, version in versions.items():
            if metadata.version(name) != version:
                raise SystemExit(f"Installed version differs from lock: {name}")
        import torch
        if torch.version.cuda is not None or "+cpu" not in torch.__version__:
            raise SystemExit("Expected CPU-only PyTorch; CUDA build detected")
        import sentence_transformers, chromadb
        print("CPU imports and lock versions verified:", torch.__version__, sentence_transformers.__version__, chromadb.__version__)


if __name__ == "__main__":
    main()
