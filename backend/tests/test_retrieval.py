"""Deterministic service tests only. These do NOT measure actual model quality."""
import math
from pathlib import Path
import re
from threading import Lock
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from sqlalchemy import delete, select

from app.core.config import Settings
from app.database.connection import create_database_engine, create_session_factory, initialize_database
from app.models.documents import Document, DocumentVersion
from app.models.retrieval import DocumentChunk, VersionIndex
from app.retrieval.service import RetrievalService


class FakeEmbeddings:
    fingerprint = "fake-v1"
    calls = 0

    def tokenizer(self, text, **kwargs):
        return {"offset_mapping": [m.span() for m in re.finditer(r"\S+", text)]}

    def encode(self, texts):
        self.calls += len(texts)
        result = []
        for text in texts:
            vector = [1.0, 0.1] if "leave" in text.lower() else [0.1, 1.0]
            norm = math.sqrt(sum(v * v for v in vector))
            result.append([v / norm for v in vector])
        return result


class FakeVectors:
    def __init__(self):
        self.rows = {}
        self.fail = False

    def upsert(self, chunks, vectors, version_id, document_id, fingerprint):
        if self.fail:
            raise RuntimeError("synthetic vector write failure")
        for c, v in zip(chunks, vectors):
            self.rows[c.id] = (v, version_id, document_id, fingerprint)

    def delete_version(self, version_id):
        self.rows = {key: row for key, row in self.rows.items() if row[1] != version_id}

    def delete_document(self, document_id):
        self.rows = {key: row for key, row in self.rows.items() if row[2] != document_id}

    def ids_for_version(self, version_id):
        return {key for key, row in self.rows.items() if row[1] == version_id}

    def query(self, vector, versions, fingerprint, k):
        rows = [(key, 1 - sum(a * b for a, b in zip(vector, row[0]))) for key, row in self.rows.items() if row[1] in versions and row[3] == fingerprint]
        return sorted(rows, key=lambda row: row[1])[:k]


@pytest.fixture
def retrieval():
    engine = create_database_engine(Path(":memory:"))
    initialize_database(engine)
    sessions = create_session_factory(engine)
    def version(version_id):
        with sessions() as session:
            return session.get(DocumentVersion, version_id)
    documents = SimpleNamespace(sessions=sessions, lock=Lock(), version=version)
    service = RetrievalService(Settings(_env_file=None), documents, FakeEmbeddings(), FakeVectors())
    yield service
    engine.dispose()


def add(service, doc="doc1", version="v1", number=1, text="Leave requests need thirty days notice", status="extracted"):
    with service.sessions.begin() as session:
        if not session.get(Document, doc):
            session.add(Document(id=doc, workspace_id="local", title=doc, status="extracted"))
            session.flush()
        session.add(DocumentVersion(id=version, document_id=doc, number=number, workspace_id="local", filename="policy.txt",
            file_type="txt", size_bytes=len(text), content_hash=version, status=status,
            original_text=text, normalized_text=text, passages=[{"identifier": "text-1", "original_text": text}]))


def test_index_search_and_citation_metadata(retrieval):
    add(retrieval)
    assert retrieval.index("v1")["status"] == "ready"
    hit = retrieval.search("leave", 5)[0]
    assert hit["version_id"] == "v1" and hit["document_id"] == "doc1"
    assert hit["page_number"] is None and hit["passage_id"] == "text-1"
    assert hit["text"] == "Leave requests need thirty days notice"


def test_duplicate_index_reuses_and_repairs_missing_vectors(retrieval):
    add(retrieval)
    retrieval.index("v1")
    calls = retrieval.embedder.calls
    assert retrieval.index("v1")["reused"]
    assert retrieval.embedder.calls == calls
    retrieval.vectors.delete_version("v1")
    assert not retrieval.index("v1")["reused"]
    assert retrieval.embedder.calls == calls  # Cached vectors reused during repair.
    assert retrieval.search("leave", 1)


def test_new_version_suppresses_old_until_indexed(retrieval):
    add(retrieval)
    retrieval.index("v1")
    add(retrieval, version="v2", number=2, text="Leave requests need sixty days notice")
    assert retrieval.search("leave", 5) == []
    retrieval.index("v2")
    assert {hit["version_id"] for hit in retrieval.search("leave", 5)} == {"v2"}


def test_failed_extraction_does_not_replace_active_source(retrieval):
    add(retrieval)
    retrieval.index("v1")
    add(retrieval, version="v2", number=2, status="extraction_failed")
    with pytest.raises(HTTPException) as error:
        retrieval.index("v2")
    assert error.value.status_code == 409
    assert retrieval.search("leave", 1)[0]["version_id"] == "v1"


def test_vector_failure_is_not_ready_and_can_retry(retrieval):
    add(retrieval)
    retrieval.vectors.fail = True
    with pytest.raises(HTTPException):
        retrieval.index("v1")
    assert retrieval.status("v1")["status"] == "index_failed"
    assert retrieval.search("leave", 1) == []
    retrieval.vectors.fail = False
    assert retrieval.index("v1")["status"] == "ready"


def test_document_filter_deletion_and_source_cleanup(retrieval):
    add(retrieval)
    add(retrieval, doc="doc2", version="v2", text="Network passwords rotate regularly")
    retrieval.index("v1")
    retrieval.index("v2")
    assert all(hit["document_id"] == "doc2" for hit in retrieval.search("leave", 5, "doc2"))
    with retrieval.sessions.begin() as session:
        session.get(Document, "doc1").status = "deleting"
    assert all(hit["document_id"] != "doc1" for hit in retrieval.search("leave", 5))
    retrieval.delete_vectors("doc1")
    with retrieval.sessions.begin() as session:
        session.execute(delete(Document).where(Document.id == "doc1"))
    assert not retrieval.vectors.ids_for_version("v1")
    with retrieval.sessions() as session:
        assert not session.scalars(select(DocumentChunk).where(DocumentChunk.version_id == "v1")).all()


def test_interrupted_state_and_changed_configuration_fail_closed(retrieval):
    add(retrieval)
    retrieval.index("v1")
    retrieval.embedder.fingerprint = "different-model"
    assert retrieval.search("leave", 1) == []
    with retrieval.sessions.begin() as session:
        session.get(VersionIndex, "v1").status = "indexing"
    retrieval.recover_interrupted()
    assert retrieval.status("v1")["status"] == "index_failed"


def test_sql_rejects_stale_vector_candidate(retrieval):
    add(retrieval)
    retrieval.index("v1")
    retrieval.vectors.rows["invented-chunk"] = ([1.0, 0.0], "v1", "doc1", retrieval.fingerprint)
    assert all(hit["chunk_id"] != "invented-chunk" for hit in retrieval.search("leave", 5))


def test_impact_excludes_changed_document_before_top_k(retrieval):
    add(retrieval)
    add(retrieval,doc="handbook",version="v2",text="Leave requests need fifteen days notice")
    retrieval.index("v1"); retrieval.index("v2")
    hits=retrieval.search("leave",1,exclude_document_id="doc1")
    assert len(hits)==1 and hits[0]['document_id']=='handbook'


def test_llm_memory_reservation_preserves_ready_index(retrieval):
    add(retrieval); retrieval.index('v1')
    retrieval.embedder.suspended=True
    for operation in [lambda:retrieval.search('leave',1),lambda:retrieval.index('v1')]:
        with pytest.raises(HTTPException) as exc: operation()
        assert exc.value.status_code==409
    assert retrieval.status('v1')['status']=='ready'
