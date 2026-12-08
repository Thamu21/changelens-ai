"""Manifest checks need neither model weights nor model dependencies."""
import pytest

from app.embeddings.model_spec import MODEL_FILES, MODEL_ID, MODEL_REVISION, valid_manifest


def manifest():
    return {"model": MODEL_ID, "revision": MODEL_REVISION,
            "sha256": {name: "a" * 64 for name in MODEL_FILES}}


def test_complete_pinned_manifest_is_valid():
    assert valid_manifest(manifest())


@pytest.mark.parametrize("value", [None, [], {}, {"sha256": []}])
def test_malformed_manifest_is_rejected(value):
    assert not valid_manifest(value)


@pytest.mark.parametrize("field,value", [
    ("model", "other-model"), ("revision", "other-revision"), ("sha256", {}),
    ("sha256", {MODEL_FILES[0]: "a" * 64}),
])
def test_wrong_identity_or_incomplete_file_set_is_rejected(field, value):
    data = manifest()
    data[field] = value
    assert not valid_manifest(data)


@pytest.mark.parametrize("checksum", [None, 123, "a" * 63, "g" * 64])
def test_invalid_checksum_is_rejected(checksum):
    data = manifest()
    data["sha256"][MODEL_FILES[0]] = checksum
    assert not valid_manifest(data)


def test_unexpected_file_is_rejected():
    data = manifest()
    data["sha256"]["../outside"] = "a" * 64
    assert not valid_manifest(data)
