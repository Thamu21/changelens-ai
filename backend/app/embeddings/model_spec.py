import re


MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
MODEL_FILES = ["model.safetensors", "config.json", "modules.json", "sentence_bert_config.json",
               "config_sentence_transformers.json", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "vocab.txt", "1_Pooling/config.json", "README.md"]


def valid_manifest(manifest: object) -> bool:
    """Require the complete pinned file set before trusting cached checksums."""
    if not isinstance(manifest, dict):
        return False
    hashes = manifest.get("sha256")
    return (
        manifest.get("model") == MODEL_ID
        and manifest.get("revision") == MODEL_REVISION
        and isinstance(hashes, dict)
        and set(hashes) == set(MODEL_FILES)
        and all(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value)
                for value in hashes.values())
    )
