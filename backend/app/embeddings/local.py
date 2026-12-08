import hashlib
import importlib.metadata as metadata
import json
import os

from app.core.config import PROJECT_ROOT
from app.embeddings.model_spec import MODEL_ID, MODEL_REVISION, valid_manifest
from app.ingestion.chunking import slices


class LocalEmbeddings:
    """Lazy CPU model. No network/model downloads in application requests."""
    def __init__(self, settings):
        self.settings = settings
        self._model = None
        self.suspended = False

    @property
    def fingerprint(self):
        versions = {name: metadata.version(name) for name in ["torch", "sentence-transformers", "transformers"]}
        return hashlib.sha256(json.dumps([MODEL_ID, MODEL_REVISION, versions, "mean-normalized-windows-v1", 220, 20], sort_keys=True).encode()).hexdigest()

    def load(self):
        if self.suspended:
            raise RuntimeError("Embedding inference is suspended during impact generation")
        if self._model is not None:
            return self._model
        lock = PROJECT_ROOT / "backend/embedding-model.lock.json"
        if not lock.is_file():
            raise RuntimeError("Download the pinned embedding model explicitly before indexing")
        manifest = json.loads(lock.read_text(encoding="utf-8"))
        if not valid_manifest(manifest):
            raise RuntimeError("Embedding model manifest differs from pinned specification")
        for filename, expected in manifest["sha256"].items():
            digest = hashlib.sha256()
            with (self.settings.embedding_model_dir / filename).open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            if digest.hexdigest() != expected:
                raise RuntimeError("Embedding model file integrity check failed")
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
        import torch
        if torch.version.cuda is not None:
            raise RuntimeError("CPU-only torch is required for this configuration")
        torch.set_num_threads(self.settings.embedding_threads)
        from sentence_transformers import SentenceTransformer
        self._model = SentenceTransformer(str(self.settings.embedding_model_dir), device="cpu",
            local_files_only=True, trust_remote_code=False, model_kwargs={"use_safetensors": True})
        if not self._model.tokenizer.is_fast or self._model.get_embedding_dimension() != 384:
            self._model = None
            raise RuntimeError("Unexpected model tokenizer or vector dimension")
        return self._model

    def unload(self):
        """Release CPU model weights before LLM inference; allocator RSS may persist."""
        import gc
        self._model = None
        gc.collect()

    @property
    def tokenizer(self):
        return self.load().tokenizer

    def encode(self, texts: list[str]) -> list[list[float]]:
        import numpy as np
        model = self.load()
        results = []
        all_windows, counts = [], []
        # Batches of bounded windows avoid silently truncating a 400-token source chunk.
        for text in texts:
            windows = [value for _, _, value in slices(text, model.tokenizer, 220, 20)]
            if not windows:
                raise ValueError("Cannot embed empty text")
            if any(len(model.tokenizer.backend_tokenizer.encode(value, add_special_tokens=True).ids) > model.max_seq_length for value in windows):
                raise ValueError("Embedding window exceeds model limit; refusing silent truncation")
            all_windows.extend(windows)
            counts.append(len(windows))
        if not all_windows:
            return []
        vectors = model.encode(all_windows, batch_size=self.settings.embedding_batch_size,
            convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)
        offset = 0
        for count in counts:
            mean = np.mean(vectors[offset:offset + count], axis=0)
            offset += count
            norm = np.linalg.norm(mean)
            if not np.isfinite(norm) or norm <= 0:
                raise RuntimeError("Embedding contains invalid values")
            results.append((mean / norm).astype(float).tolist())
        return results
