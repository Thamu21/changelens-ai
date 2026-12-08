import re

import pytest

from app.ingestion.chunking import chunk_passages, slices


def word_tokenizer(text, **kwargs):
    """Deterministic test tokenizer only; runtime uses MiniLM's tokenizer."""
    return {"offset_mapping": [match.span() for match in re.finditer(r"\S+", text)]}


def test_exact_offsets_and_overlap_cover_source():
    text = "  Leave\r\nrequests need thirty days of advance notice.  "
    windows = list(slices(text, word_tokenizer, 4, 1))
    assert all(text[a:b] == value for a, b, value in windows)
    assert windows[0][0] == 0 and windows[-1][1] == len(text)
    assert all(right[0] <= left[1] for left, right in zip(windows, windows[1:]))
    assert all(len(re.findall(r"\S+", value)) <= 4 for _, _, value in windows)


def test_chunks_preserve_heading_page_and_stable_identity():
    passages = [{"identifier": "page-2", "original_text": "Leave policy requires thirty days notice", "page_number": 2, "section_heading": "Leave"}]
    first = chunk_passages("v1", passages, word_tokenizer, 4, 1, "config1")
    assert first == chunk_passages("v1", passages, word_tokenizer, 4, 1, "config1")
    assert first[0].page_number == 2 and first[0].section_heading == "Leave"
    assert first[0].id != chunk_passages("v2", passages, word_tokenizer, 4, 1, "config1")[0].id
    assert first[0].id != chunk_passages("v1", passages, word_tokenizer, 4, 1, "config2")[0].id


@pytest.mark.parametrize("budget,overlap", [(0, 0), (4, 4), (4, -1)])
def test_bad_budget_rejected(budget, overlap):
    with pytest.raises(ValueError):
        list(slices("test", word_tokenizer, budget, overlap))


def test_no_cross_passage_chunks_and_no_fabricated_pages():
    passages = [{"identifier": "p1", "original_text": "first heading"}, {"identifier": "p2", "original_text": "second section"}]
    chunks = chunk_passages("v", passages, word_tokenizer, 400, 40, "f")
    assert [c.text for c in chunks] == [p["original_text"] for p in passages]
    assert all(c.page_number is None for c in chunks)
    assert list(slices("  ", word_tokenizer, 4, 0)) == []
