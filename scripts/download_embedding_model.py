"""Explicit one-time model download; the application never downloads a model."""
import hashlib
import json
import os
from pathlib import Path
import sys

from check_resources import require_resources

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.embeddings.model_spec import MODEL_FILES, MODEL_ID, MODEL_REVISION, valid_manifest


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    require_resources()
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
    from huggingface_hub import HfApi, snapshot_download
    directory = ROOT / ".cache/models/all-MiniLM-L6-v2"
    lock_path = ROOT / "backend/embedding-model.lock.json"
    if lock_path.exists():
        try:
            manifest = json.loads(lock_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            manifest = None
        if valid_manifest(manifest) and all((directory / n).is_file() and digest(directory / n) == h for n, h in manifest["sha256"].items()):
            print("Existing pinned model files verified; no download needed.")
            return
    info = HfApi(token=False).model_info(MODEL_ID, revision=MODEL_REVISION, files_metadata=True)
    sizes = {s.rfilename: s.size for s in info.siblings if s.rfilename in MODEL_FILES}
    if set(sizes) != set(MODEL_FILES) or any(size is None for size in sizes.values()):
        raise SystemExit("Pinned model file list differs; inspect before downloading")
    print(f"Selected model files: {sum(sizes.values()) / 1024**2:.2f} MiB. No ONNX, TensorFlow, OpenVINO or duplicate PyTorch weights.", flush=True)
    if sum(sizes.values()) > 120 * 1024**2:
        raise SystemExit("Unexpected model size; stop for review")
    snapshot_download(MODEL_ID, revision=MODEL_REVISION, allow_patterns=MODEL_FILES,
                      local_dir=str(directory), token=False, max_workers=1)
    manifest = {"model": MODEL_ID, "revision": MODEL_REVISION, "license": "Apache-2.0",
                "sha256": {name: digest(directory / name) for name in MODEL_FILES}}
    lock_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("Pinned model downloaded and SHA-256 manifest written. Runtime loads local files only.")


if __name__ == "__main__":
    main()
