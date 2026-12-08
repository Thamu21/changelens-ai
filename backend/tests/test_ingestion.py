from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.core.config import Settings
from app.database.connection import SCHEMA_REVISION, SchemaState, create_database_engine, initialize_database
from app.ingestion.parsers import ExtractionError, extract, safe_filename, validate_content
from app.main import create_app


@pytest.fixture
def app(tmp_path, monkeypatch):
    import os
    for key in list(os.environ):
        if key.startswith("CHANGELENS_"):
            monkeypatch.delenv(key)
    return create_app(Settings(_env_file=None, data_dir=tmp_path / "data"))


def test_txt_upload_versions_duplicates_and_delete(app):
    with TestClient(app) as client:
        data = b"Employees must request leave 15 days in advance."
        response = client.post("/documents/upload", files={"file": ("../../leave.txt", data)}, data={"title": "Leave policy"})
        assert response.status_code == 201, response.text
        old = response.json()
        assert old["status"] == "extracted"
        assert old["filename"] == "leave.txt"
        assert old["content_hash"] == sha256(data).hexdigest()
        assert old["original_text"] == data.decode()
        assert old["passages"][0]["page_number"] is None
        doc = old["document_id"]
        stored = app.state.documents.path(old["id"])
        assert stored.read_bytes() == data
        assert client.post("/documents/upload", files={"file": ("copy.txt", data)}).status_code == 409
        newer = client.post(f"/documents/{doc}/versions", files={"file": ("leave.txt", data.replace(b"15", b"30"))})
        assert newer.status_code == 201
        assert newer.json()["number"] == 2
        assert client.get(f"/versions/{old['id']}").json()["original_text"] == data.decode()
        assert len(client.get(f"/documents/{doc}/versions").json()) == 2
        assert client.get("/documents?q=Leave").json()[0]["title"] == "Leave policy"
        assert client.get("/documents?q=unrelated").json() == []
        assert client.delete(f"/documents/{doc}").status_code == 204
        assert not stored.exists()
        assert client.get(f"/documents/{doc}").status_code == 404
        assert client.get(f"/versions/{old['id']}").status_code == 404
        assert client.get("/documents").json() == []


@pytest.mark.parametrize("filename,data,status", [
    ("payload.exe", b"MZbad", 415), ("empty.txt", b"", 422),
    ("fake.pdf", b"not a PDF", 422), ("fake.docx", b"not a ZIP", 422),
    ("binary.txt", b"\x00\x01", 422), ("encoding.txt", b"\xff", 422),
])
def test_invalid_files_leave_no_records(app, filename, data, status):
    with TestClient(app) as client:
        response = client.post("/documents/upload", files={"file": (filename, data)})
        assert response.status_code == status
        assert client.get("/documents").json() == []
        assert list(app.state.documents.storage.iterdir()) == []


def test_size_limit_and_streamed_body(app):
    app.state.settings.max_upload_bytes = 8
    with TestClient(app) as client:
        response = client.post("/documents/upload", files={"file": ("large.txt", b"a" * 9)})
        assert response.status_code == 413
    from app.core.upload_limit import UploadLimitMiddleware
    import asyncio
    messages = []
    async def downstream(scope, receive, send):
        await receive()
    async def receive():
        return {"type": "http.request", "body": b"a" * 9, "more_body": False}
    async def send(message):
        messages.append(message)
    asyncio.run(UploadLimitMiddleware(downstream, 8)({"type": "http", "method": "POST", "headers": []}, receive, send))
    assert messages[0]["status"] == 413


def test_docx_paragraph_heading_and_table(app):
    from docx import Document
    document = Document()
    document.add_heading("Leave", level=1)
    document.add_paragraph("Request 15 days before leave.")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Days"
    table.cell(0, 1).text = "15"
    content = BytesIO()
    document.save(content)
    with TestClient(app) as client:
        response = client.post("/documents/upload", files={"file": ("leave.docx", content.getvalue())})
        assert response.status_code == 201, response.text
        result = response.json()
        assert result["status"] == "extracted"
        assert "Days\t15" in result["original_text"]
        assert result["passages"][1]["section_heading"] == "Leave"
        assert all(p["page_number"] is None for p in result["passages"])
        assert result["limitations"]


def pdf_bytes(with_text=True):
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    if with_text:
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"), NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 72 720 Td (Request leave 15 days ahead.) Tj ET")
        page[NameObject("/Contents")] = writer._add_object(stream)
    content = BytesIO()
    writer.write(content)
    return content.getvalue()


def test_pdf_text_and_blank_page_error(app):
    with TestClient(app) as client:
        result = client.post("/documents/upload", files={"file": ("policy.pdf", pdf_bytes())}).json()
        assert result["status"] == "extracted"
        assert "15 days" in result["original_text"]
        assert result["passages"][0]["page_number"] == 1
        failed = client.post("/documents/upload", files={"file": ("blank.pdf", pdf_bytes(False))}).json()
        assert failed["status"] == "extraction_failed"
        assert "OCR" in failed["extraction_error"]
        assert failed["passages"] == []


def test_extraction_failure_is_recorded(app, monkeypatch):
    def fail(*args):
        raise ExtractionError("Synthetic failure")
    monkeypatch.setattr("app.services.documents.extract", fail)
    with TestClient(app) as client:
        response = client.post("/documents/upload", files={"file": ("policy.txt", b"valid text")})
        assert response.status_code == 201
        assert response.json()["status"] == "extraction_failed"
        assert response.json()["extraction_error"] == "Synthetic failure"


def test_docx_archive_limits():
    content = BytesIO()
    with ZipFile(content, "w") as archive:
        archive.writestr("[Content_Types].xml", "x")
        archive.writestr("word/document.xml", "x" * 20)
    with pytest.raises(ExtractionError, match="expanded"):
        validate_content(content.getvalue(), "docx", 10)
    content = BytesIO()
    with ZipFile(content, "w") as archive:
        archive.writestr("../escape", "x")
        archive.writestr("[Content_Types].xml", "x")
        archive.writestr("word/document.xml", "x")
    with pytest.raises(ExtractionError, match="unsafe"):
        validate_content(content.getvalue(), "docx", 100)


def test_extraction_character_limit_and_exact_text():
    text = "  Policy\r\nLeave: 15 days.  "
    passages, _ = extract(text.encode(), "txt", 100, 10)
    assert passages[0]["original_text"] == text
    assert passages[0]["normalized_text"] == "Policy Leave: 15 days."
    with pytest.raises(ExtractionError, match="character"):
        extract(text.encode(), "txt", 5, 10)


def test_additive_revision_one_migration(tmp_path):
    from sqlalchemy.orm import Session
    engine = create_database_engine(tmp_path / "old.sqlite3")
    try:
        SchemaState.__table__.create(engine)
        with Session(engine) as session, session.begin():
            session.add(SchemaState(id=1, revision=1))
        initialize_database(engine)
        assert {"documents", "document_versions", "schema_state"}.issubset(inspect(engine).get_table_names())
        with Session(engine) as session:
            assert session.get(SchemaState, 1).revision == SCHEMA_REVISION
    finally:
        engine.dispose()
