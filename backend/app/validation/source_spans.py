"""Bounded, exact source spans for experimental ID-based citation selection."""
from hashlib import sha256

from app.validation.evidence import clauses


def source_spans(chunk_id: str, text: str, *, limit: int = 12, max_bytes: int = 2400) -> list[dict]:
    if len(text.encode('utf-8')) > max_bytes:
        raise ValueError('Source exceeds span prompt budget')
    spans = []
    position = 0
    for clause in clauses(text):
        start = text.find(clause, position)
        if start < 0:
            raise ValueError('Source span offsets unavailable')
        end = start + len(clause)
        position = end
        if not clause.strip():
            continue
        if len(spans) >= limit:
            raise ValueError('Source exceeds span count budget')
        identifier = sha256(f'{chunk_id}:{start}:{end}:{clause}'.encode()).hexdigest()[:20]
        spans.append({'id': identifier, 'start': start, 'end': end, 'text': clause})
    if not spans:
        raise ValueError('No selectable source spans')
    return spans
