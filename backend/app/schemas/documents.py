from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator


class Timestamps(BaseModel):
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at")
    @classmethod
    def expose_utc(cls, value: datetime) -> datetime:
        # SQLite strips timezone metadata; all persisted timestamps are UTC.
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


class DocumentResponse(Timestamps):
    model_config = ConfigDict(from_attributes=True)
    id: str
    workspace_id: str
    title: str
    status: str
    created_at: datetime
    updated_at: datetime


class SourcePassage(BaseModel):
    identifier: str
    original_text: str
    normalized_text: str
    page_number: int | None
    section_heading: str | None


class VersionSummary(Timestamps):
    model_config = ConfigDict(from_attributes=True)
    id: str
    document_id: str
    number: int
    filename: str
    file_type: Literal["txt", "pdf", "docx"]
    size_bytes: int
    content_hash: str
    status: str
    extraction_error: str | None
    limitations: list[str]
    created_at: datetime
    updated_at: datetime


class VersionResponse(VersionSummary):
    original_text: str
    normalized_text: str
    passages: list[SourcePassage]
