from hashlib import sha256
import json

from fastapi import HTTPException
from sqlalchemy import delete, func, select

from app.embeddings.local import LocalEmbeddings
from app.ingestion.chunking import chunk_passages
from app.ingestion.parsers import normalize
from app.models.documents import Document, DocumentVersion
from app.models.retrieval import DocumentChunk, EmbeddingCache, VersionIndex
from app.retrieval.vector_store import VectorStore


class RetrievalService:
    def __init__(self, settings, documents, embedder=None, vectors=None):
        self.settings, self.documents = settings, documents
        self.sessions = documents.sessions
        self.lock = documents.lock
        self.embedder = embedder or LocalEmbeddings(settings)
        self._vectors = vectors

    @property
    def vectors(self):
        if self._vectors is None:
            self._vectors = VectorStore(self.settings.data_dir / "chroma")
        return self._vectors

    @property
    def fingerprint(self):
        return sha256(json.dumps([self.embedder.fingerprint, self.settings.chunk_tokens, self.settings.chunk_overlap, "source-slices-v1"]).encode()).hexdigest()

    def recover_interrupted(self):
        with self.sessions.begin() as session:
            for row in session.scalars(select(VersionIndex).where(VersionIndex.status == "indexing")):
                row.status, row.error = "index_failed", "Indexing interrupted; retry explicitly"

    def index(self, version_id):
        with self.lock:
            if getattr(self.embedder,"suspended",False):
                raise HTTPException(409,"Embedding operations are paused during impact generation")
            version = self.documents.version(version_id)
            if version.status != "extracted":
                raise HTTPException(409, "Only successfully extracted versions can be indexed")
            try:
                fingerprint = self.fingerprint
                tokenizer = self.embedder.tokenizer
                with self.sessions() as session:
                    state = session.get(VersionIndex, version_id)
                    ids = set(session.scalars(select(DocumentChunk.id).where(DocumentChunk.version_id == version_id)))
                    if state and state.status == "ready" and state.fingerprint == fingerprint and ids and ids == self.vectors.ids_for_version(version_id):
                        return {"version_id": version_id, "status": "ready", "chunk_count": len(ids), "reused": True}
                with self.sessions.begin() as session:
                    session.merge(VersionIndex(version_id=version_id, fingerprint=fingerprint, status="indexing", error=None, chunk_count=0))
                chunks = chunk_passages(version_id, version.passages, tokenizer,
                    self.settings.chunk_tokens, self.settings.chunk_overlap, fingerprint)
                if not chunks:
                    raise ValueError("No indexable source chunks")
                if len(chunks) > self.settings.max_chunks_per_version:
                    raise ValueError("Too many chunks; reduce document size")
                vectors = []
                for start in range(0, len(chunks), self.settings.embedding_batch_size):
                    batch = chunks[start:start + self.settings.embedding_batch_size]
                    keys = [sha256((self.embedder.fingerprint + c.text).encode()).hexdigest() for c in batch]
                    with self.sessions() as session:
                        cached = {key: session.get(EmbeddingCache, key) for key in keys}
                    missing = list(dict.fromkeys(key for key in keys if cached[key] is None))
                    texts = {key: c.text for key, c in zip(keys, batch)}
                    generated = self.embedder.encode([texts[key] for key in missing]) if missing else []
                    fresh = dict(zip(missing, generated))
                    with self.sessions.begin() as session:
                        for key, vector in fresh.items():
                            session.merge(EmbeddingCache(key=key, fingerprint=self.embedder.fingerprint, vector=vector))
                    vectors.extend(cached[key].vector if cached[key] is not None else fresh[key] for key in keys)
                self.vectors.delete_version(version_id)
                self.vectors.upsert(chunks, vectors, version_id, version.document_id, fingerprint)
                with self.sessions.begin() as session:
                    session.execute(delete(DocumentChunk).where(DocumentChunk.version_id == version_id))
                    for ordinal, chunk in enumerate(chunks):
                        session.add(DocumentChunk(id=chunk.id, version_id=version_id, document_id=version.document_id,
                            workspace_id="local", ordinal=ordinal, passage_id=chunk.passage_id, start=chunk.start,
                            end=chunk.end, original_text=chunk.text, normalized_text=normalize(chunk.text),
                            page_number=chunk.page_number, section_heading=chunk.section_heading, fingerprint=fingerprint))
                    state = session.get(VersionIndex, version_id)
                    state.status, state.error, state.chunk_count = "ready", None, len(chunks)
                return {"version_id": version_id, "status": "ready", "chunk_count": len(chunks), "reused": False}
            except HTTPException:
                raise
            except Exception as exc:
                # No failed model load or partial vector write is advertised as ready.
                with self.sessions.begin() as session:
                    state = session.get(VersionIndex, version_id)
                    if state:
                        state.status, state.error = "index_failed", "Indexing failed; verify local model/dependencies and retry"
                    else:
                        session.add(VersionIndex(version_id=version_id, fingerprint="unavailable", status="index_failed",
                            error="Indexing failed; verify local model/dependencies and retry", chunk_count=0))
                raise HTTPException(503, "Indexing unavailable or failed; verify local model/dependencies and retry") from exc

    def status(self, version_id):
        self.documents.version(version_id)
        with self.sessions() as session:
            state = session.get(VersionIndex, version_id)
            return {"version_id": version_id, "status": state.status if state else "not_indexed",
                    "chunk_count": state.chunk_count if state else 0, "error": state.error if state else None}

    def active_versions(self, session, document_id=None, exclude_document_id=None):
        # Fail closed: a newly extracted version suppresses the old one even before indexing.
        latest = select(DocumentVersion.document_id, func.max(DocumentVersion.number).label("number")).where(
            DocumentVersion.status == "extracted", DocumentVersion.workspace_id == "local").group_by(DocumentVersion.document_id).subquery()
        stmt = select(DocumentVersion.id).join(latest, (DocumentVersion.document_id == latest.c.document_id) & (DocumentVersion.number == latest.c.number)).join(
            Document, Document.id == DocumentVersion.document_id).join(VersionIndex, VersionIndex.version_id == DocumentVersion.id).where(
                Document.workspace_id == "local", Document.status != "deleting", VersionIndex.status == "ready", VersionIndex.fingerprint == self.fingerprint)
        if document_id:
            stmt = stmt.where(Document.id == document_id)
        if exclude_document_id:
            stmt = stmt.where(Document.id != exclude_document_id)
        return list(session.scalars(stmt))

    def search(self, query, top_k, document_id=None, exclude_document_id=None):
        with self.lock:
            if getattr(self.embedder,"suspended",False):
                raise HTTPException(409,"Embedding operations are paused during impact generation")
            try:
                with self.sessions() as session:
                    active = self.active_versions(session, document_id, exclude_document_id)
                if not active:
                    return []
                vector = self.embedder.encode([query])[0]
                candidates = self.vectors.query(vector, active, self.fingerprint, top_k * 3)
                hits, seen = [], set()
                with self.sessions() as session:
                    for chunk_id, distance in candidates:
                        chunk = session.get(DocumentChunk, chunk_id)
                        if (not chunk or chunk.version_id not in active or chunk.workspace_id != "local"
                                or chunk.fingerprint != self.fingerprint or chunk_id in seen):
                            continue
                        document = session.get(Document, chunk.document_id)
                        if not document or document.status == "deleting":
                            continue
                        seen.add(chunk_id)
                        hits.append({"chunk_id": chunk.id, "document_id": document.id, "document_title": document.title,
                            "version_id": chunk.version_id, "passage_id": chunk.passage_id,
                            "page_number": chunk.page_number, "section_heading": chunk.section_heading,
                            "start": chunk.start, "end": chunk.end, "text": chunk.original_text,
                            "similarity": max(-1.0, min(1.0, 1.0 - float(distance)))})
                        if len(hits) == top_k:
                            break
                return hits
            except Exception as exc:
                raise HTTPException(503, "Semantic search unavailable; verify local index/model") from exc

    def delete_vectors(self, document_id):
        # Called while DocumentService holds the shared lock and has hidden the document.
        if self._vectors is not None or (self.settings.data_dir / "chroma").exists():
            self.vectors.delete_document(document_id)
        # Cached vectors are derived data. Clear them on deletion rather than
        # retain embeddings of a removed source through cross-document reuse.
        with self.sessions.begin() as session:
            session.execute(delete(EmbeddingCache))
