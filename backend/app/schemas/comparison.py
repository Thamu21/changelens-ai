from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CompareRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    old_version_id: UUID
    new_version_id: UUID
    semantic: bool = False


class SourceReference(BaseModel):
    version_id: str
    passage_id: str
    page_number: int | None = None
    section_heading: str | None = None
    start: int
    end: int
    text: str


class EditSpan(BaseModel):
    operation: Literal["insert", "delete", "replace"]
    old_start: int
    old_end: int
    new_start: int
    new_end: int


class ChangeRecord(BaseModel):
    id: str
    operation: Literal["ADDED", "REMOVED", "MODIFIED", "REORDERED"]
    categories: list[str]
    meaningful: bool
    review_required: bool
    old: SourceReference | None
    new: SourceReference | None
    edits: list[EditSpan] = Field(default_factory=list)
    old_values: list[str] = Field(default_factory=list)
    new_values: list[str] = Field(default_factory=list)
    semantic_similarity: float | None = None
    explanation: str


class ComparisonResponse(BaseModel):
    id: str
    document_id: str
    old_version_id: str
    new_version_id: str
    algorithm: str
    semantic: bool
    model_fingerprint: str | None
    total_changes: int
    meaningful_changes: int
    cosmetic_changes: int
    processing_seconds: float
    limitations: list[str]
    changes: list[ChangeRecord]
