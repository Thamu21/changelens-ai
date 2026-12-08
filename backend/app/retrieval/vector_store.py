"""Chroma stores embeddings only; source passages remain authoritative in SQLite."""
class VectorStore:
    def __init__(self, path):
        import chromadb
        from chromadb.config import Settings
        self.client = chromadb.PersistentClient(path=str(path), settings=Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(
            "changelens_source_chunks_v1", embedding_function=None,
            configuration={"hnsw": {"space": "cosine"}},
        )

    def upsert(self, chunks, vectors, version_id, document_id, fingerprint):
        for start in range(0, len(chunks), 64):
            group = chunks[start:start + 64]
            self.collection.upsert(ids=[c.id for c in group], embeddings=vectors[start:start + 64],
                metadatas=[{"version_id": version_id, "document_id": document_id,
                            "workspace_id": "local", "fingerprint": fingerprint} for _ in group])

    def delete_version(self, version_id):
        self.collection.delete(where={"version_id": version_id})

    def delete_document(self, document_id):
        self.collection.delete(where={"document_id": document_id})

    def ids_for_version(self, version_id):
        return set(self.collection.get(where={"version_id": version_id}, include=[])["ids"])

    def query(self, vector, versions, fingerprint, k):
        if not versions or self.collection.count() == 0:
            return []
        result = self.collection.query(query_embeddings=[vector], n_results=min(k, self.collection.count()),
            where={"$and": [{"version_id": {"$in": versions}}, {"fingerprint": fingerprint}, {"workspace_id": "local"}]},
            include=["distances"])
        return list(zip(result["ids"][0], result["distances"][0]))
