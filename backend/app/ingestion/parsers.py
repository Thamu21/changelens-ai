from dataclasses import dataclass, asdict
from io import BytesIO
from pathlib import PurePosixPath
import re
import unicodedata
from zipfile import BadZipFile, ZipFile


class ExtractionError(ValueError):
    """A safe, user-facing parser failure."""


@dataclass
class Passage:
    identifier: str
    original_text: str
    normalized_text: str
    page_number: int | None = None
    section_heading: str | None = None


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text).split())


def safe_filename(filename: str) -> tuple[str, str]:
    # Filename is display metadata only; never a storage path.
    name = filename.replace("\\", "/").rsplit("/", 1)[-1]
    name = "".join(c for c in name if ord(c) >= 32 and ord(c) != 127).strip()
    if not name or len(name) > 255:
        raise ExtractionError("Filename must contain 1–255 display characters")
    extension = PurePosixPath(name).suffix.lower().lstrip(".")
    if extension not in {"txt", "pdf", "docx"}:
        raise ExtractionError("Supported file types are PDF, DOCX and TXT")
    return name, extension


def validate_content(data: bytes, extension: str, expanded_limit: int) -> None:
    if not data:
        raise ExtractionError("Empty files are not supported")
    if extension == "pdf" and not data.startswith(b"%PDF-"):
        raise ExtractionError("File does not have a PDF signature")
    if extension == "txt":
        try:
            decoded = data.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ExtractionError("TXT must be UTF-8 encoded") from exc
        if any(ord(c) < 32 and c not in "\n\r\t\f" for c in decoded):
            raise ExtractionError("TXT contains binary control characters")
    if extension == "docx":
        try:
            with ZipFile(BytesIO(data)) as archive:
                infos = archive.infolist()
                names = {i.filename for i in infos}
                if len(infos) > 2000 or sum(i.file_size for i in infos) > expanded_limit:
                    raise ExtractionError("DOCX expanded content exceeds the safety limit")
                if len(names) != len(infos):
                    raise ExtractionError("DOCX contains duplicate archive entries")
                for item in infos:
                    path = PurePosixPath(item.filename)
                    if path.is_absolute() or ".." in path.parts or "\\" in item.filename or ":" in item.filename:
                        raise ExtractionError("DOCX contains an unsafe archive path")
                    if item.flag_bits & 1:
                        raise ExtractionError("Encrypted DOCX archives are unsupported")
                if not {"[Content_Types].xml", "word/document.xml"}.issubset(names):
                    raise ExtractionError("File is not a DOCX document")
                if any("vbaproject" in name.lower() for name in names):
                    raise ExtractionError("Macro-enabled documents are unsupported")
        except BadZipFile as exc:
            raise ExtractionError("DOCX archive is invalid") from exc


def extract(data: bytes, extension: str, max_characters: int, max_pages: int) -> tuple[list[dict], list[str]]:
    passages: list[Passage] = []
    limitations: list[str] = []
    total = 0

    def add(text: str, identifier: str, page: int | None = None, heading: str | None = None):
        nonlocal total
        total += len(text)
        if total > max_characters:
            raise ExtractionError("Extracted text exceeds the configured character limit")
        if text.strip():
            passages.append(Passage(identifier, text, normalize(text), page, heading))

    try:
        if extension == "txt":
            text = data.decode("utf-8-sig")
            add(text, "text-1")
            limitations.append("TXT has no reliable pagination or heading metadata.")
        elif extension == "pdf":
            from pypdf import PdfReader
            reader = PdfReader(BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise ExtractionError("Encrypted PDFs are unsupported")
            if len(reader.pages) > max_pages:
                raise ExtractionError("PDF exceeds the configured page limit")
            for number, page in enumerate(reader.pages, 1):
                text = page.extract_text() or ""
                if not text.strip():
                    raise ExtractionError(f"PDF page {number} has no extractable text; scanned or blank pages require review. OCR is unavailable.")
                add(text, f"page-{number}", number)
            limitations.append("PDF reading order, tables and embedded-image text may not be preserved; OCR is unavailable.")
        else:
            from docx import Document
            from docx.text.paragraph import Paragraph
            document = Document(BytesIO(data))
            heading = None
            for number, block in enumerate(document.iter_inner_content(), 1):
                if isinstance(block, Paragraph):
                    if block.style and block.style.name.startswith("Heading"):
                        heading = block.text
                    add(block.text, f"paragraph-{number}", heading=heading)
                else:
                    for row_number, row in enumerate(block.rows, 1):
                        add("\t".join(cell.text for cell in row.cells), f"table-{number}-row-{row_number}", heading=heading)
            limitations.append("DOCX pagination is unavailable. Headers, footers, comments, revisions, text boxes, images and nested tables may be omitted; merged cells can repeat.")
    except ExtractionError:
        raise
    except ImportError:
        raise
    except Exception as exc:
        raise ExtractionError("Document extraction failed; the file may be malformed or unsupported") from exc
    if not passages:
        raise ExtractionError("Document contains no extractable text")
    return [asdict(p) for p in passages], limitations
