import hashlib
from pathlib import Path
from threading import Lock
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from app.ingestion.parsers import ExtractionError, extract, normalize, safe_filename, validate_content
from app.models.documents import Document, DocumentVersion, now


class DocumentService:
    def __init__(self, settings, session_factory):
        self.settings = settings
        self.sessions = session_factory
        self.lock = Lock()
        self.index_cleanup = None
        self.storage = settings.data_dir / "uploads"
        self.storage.mkdir(parents=True, exist_ok=True)

    def path(self, version_id: str) -> Path:
        # IDs come exclusively from generated/persisted UUIDs, never uploaded names.
        return self.storage / f"{version_id}.bin"

    def ingest(self, data: bytes, filename: str, document_id: str | None, title: str | None):
        try:
            name, extension = safe_filename(filename)
        except ExtractionError as exc:
            raise HTTPException(415, str(exc)) from exc
        if len(data) > self.settings.max_upload_bytes:
            raise HTTPException(413, "File exceeds configured upload limit")
        try:
            validate_content(data, extension, self.settings.max_docx_expanded_bytes)
        except ExtractionError as exc:
            raise HTTPException(422, str(exc)) from exc
        if title is not None and (not title.strip() or len(title.strip()) > 255):
            raise HTTPException(422, "Title must contain 1–255 characters")
        content_hash = hashlib.sha256(data).hexdigest()
        version_id = str(uuid4())
        path = self.path(version_id)
        with self.lock:
            with self.sessions() as session:
                if session.scalar(select(DocumentVersion.id).where(DocumentVersion.content_hash == content_hash, DocumentVersion.workspace_id == "local")):
                    raise HTTPException(409, "Identical content already exists in this workspace")
                if document_id:
                    document = session.get(Document, document_id)
                    if not document or document.status == "deleting":
                        raise HTTPException(404, "Document not found")
                else:
                    document = Document(id=str(uuid4()), title=(title or name).strip(), workspace_id="local")
                    session.add(document)
                    session.flush()
                number = (session.scalar(select(func.max(DocumentVersion.number)).where(DocumentVersion.document_id == document.id)) or 0) + 1
                version = DocumentVersion(id=version_id, document_id=document.id, number=number,
                    filename=name, file_type=extension, size_bytes=len(data), content_hash=content_hash, workspace_id="local", status="processing")
                session.add(version)
                created_file = False
                try:
                    with path.open("xb") as output:
                        created_file = True
                        output.write(data)
                    document.status = "processing"
                    session.commit()
                except Exception as exc:
                    session.rollback()
                    if created_file:
                        path.unlink(missing_ok=True)
                    if isinstance(exc, IntegrityError):
                        raise HTTPException(409, "Concurrent or duplicate upload conflicts with existing content") from exc
                    raise
            try:
                passages, limitations = extract(data, extension, self.settings.max_extracted_characters, self.settings.max_pdf_pages)
                error = None
            except ImportError:
                passages, limitations, error = [], [], "Required parser dependency is unavailable"
            except ExtractionError as exc:
                passages, limitations, error = [], [], str(exc)
            with self.sessions.begin() as session:
                version = session.get(DocumentVersion, version_id)
                version.status = "extraction_failed" if error else "extracted"
                version.extraction_error = error
                version.passages, version.limitations = passages, limitations
                version.original_text = "\n\n".join(p["original_text"] for p in passages)
                version.normalized_text = normalize(version.original_text)
                document = session.get(Document, version.document_id)
                document.status = version.status
                document.updated_at = now()
            return self.version(version_id)

    def version(self, version_id: str):
        with self.sessions() as session:
            version = session.get(DocumentVersion, version_id)
            if not version or session.get(Document, version.document_id).status == "deleting":
                raise HTTPException(404, "Version not found")
            return version

    def documents(self, offset: int, limit: int, query: str | None):
        with self.sessions() as session:
            stmt = select(Document).where(Document.status != "deleting")
            if query:
                stmt = stmt.where(Document.title.contains(query, autoescape=True))
            return list(session.scalars(stmt.order_by(Document.created_at.desc(), Document.id).offset(offset).limit(limit)))

    def document(self, document_id: str):
        with self.sessions() as session:
            document = session.get(Document, document_id)
            if not document or document.status == "deleting":
                raise HTTPException(404, "Document not found")
            return document

    def versions(self, document_id: str):
        self.document(document_id)
        with self.sessions() as session:
            return list(session.scalars(select(DocumentVersion).where(DocumentVersion.document_id == document_id).order_by(DocumentVersion.number)))

    def remove(self, document_id: str):
        with self.lock:
            with self.sessions.begin() as session:
                document = session.get(Document, document_id)
                if not document:
                    raise HTTPException(404, "Document not found")
                document.status = "deleting"
                ids = list(session.scalars(select(DocumentVersion.id).where(DocumentVersion.document_id == document_id)))
            try:
                if self.index_cleanup is not None:
                    self.index_cleanup(document_id)
                for version_id in ids:
                    self.path(version_id).unlink(missing_ok=True)
            except Exception as exc:
                raise HTTPException(503, "File/index cleanup failed; repeat deletion to retry") from exc
            with self.sessions.begin() as session:
                session.execute(delete(Document).where(Document.id == document_id))

    def recover_interrupted(self):
        with self.sessions.begin() as session:
            for version in session.scalars(select(DocumentVersion).where(DocumentVersion.status == "processing")):
                version.status = "extraction_failed"
                version.extraction_error = "Extraction interrupted by application shutdown"
            for document in session.scalars(select(Document).where(Document.status == "processing")):
                document.status = "extraction_failed"
