"""Token-budgeted source slices. Offsets always refer to original passage text."""
from dataclasses import dataclass
from hashlib import sha256


@dataclass(frozen=True)
class SourceChunk:
    id: str
    passage_id: str
    start: int
    end: int
    text: str
    page_number: int | None
    section_heading: str | None


def slices(text: str, tokenizer, budget: int, overlap: int):
    if budget < 1 or not 0 <= overlap < budget:
        raise ValueError("Overlap must be nonnegative and smaller than token budget")
    backend = getattr(tokenizer, "backend_tokenizer", None)
    if backend is not None:
        # Tokenize long source text for offsets without the Transformers wrapper's
        # max-length warning. This call does not truncate or produce model vectors.
        truncation = backend.truncation
        try:
            # Sentence Transformers configures backend truncation at load time.
            # Disable it while finding all source offsets, then restore it.
            backend.no_truncation()
            offsets = [(a, b) for a, b in backend.encode(text, add_special_tokens=False).offsets if b > a]
        finally:
            if truncation:
                backend.enable_truncation(**truncation)
    else:
        encoded = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True, truncation=False)
        offsets = [(a, b) for a, b in encoded["offset_mapping"] if b > a]
    if not offsets:
        return
    position = 0
    while position < len(offsets):
        stop = min(position + budget, len(offsets))
        start_char = 0 if position == 0 else offsets[position][0]
        end_char = len(text) if stop == len(offsets) else offsets[stop][0]
        yield start_char, end_char, text[start_char:end_char]
        if stop == len(offsets):
            break
        position = stop - overlap


def chunk_passages(version_id: str, passages: list[dict], tokenizer, budget: int, overlap: int, fingerprint: str):
    chunks = []
    for passage in passages:
        for start, end, text in slices(passage["original_text"], tokenizer, budget, overlap):
            identity = f"{version_id}:{fingerprint}:{passage['identifier']}:{start}:{end}:{text}"
            chunks.append(SourceChunk(
                sha256(identity.encode()).hexdigest(), passage["identifier"], start, end, text,
                passage.get("page_number"), passage.get("section_heading"),
            ))
    return chunks
