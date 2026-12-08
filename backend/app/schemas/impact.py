from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

Impact = Literal["DIRECT_IMPACT", "POTENTIAL_IMPACT", "NO_IMPACT", "INSUFFICIENT_EVIDENCE"]
Severity = Literal["HIGH", "MEDIUM", "LOW", "NOT_APPLICABLE"]


class ModelDraft(BaseModel):
    """Experimental field validation before relationship and severity are reconciled."""
    model_config = ConfigDict(extra="forbid", strict=True)
    classification: Impact
    severity: Severity
    chunk_id: str = Field(max_length=64)
    evidence_quote: str = Field(max_length=2400)
    change_quote: str = Field(max_length=2400)
    explanation: str = Field(min_length=1, max_length=1000)
    recommendation: str = Field(min_length=1, max_length=1000)


class ModelFinding(ModelDraft):
    @model_validator(mode="after")
    def coherent(self):
        if (self.classification in {"NO_IMPACT", "INSUFFICIENT_EVIDENCE"}) != (self.severity == "NOT_APPLICABLE"):
            raise ValueError("Impact and severity disagree")
        return self


class RelationshipDecision(BaseModel):
    """Experimental relationship only; no model-authored citation or prose."""
    model_config = ConfigDict(extra="forbid", strict=True)
    classification: Impact


class SpanFinding(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    classification: Impact
    severity: Severity
    chunk_id: str = Field(max_length=64)
    evidence_span_id: str = Field(max_length=20)
    change_span_id: str = Field(max_length=20)
    explanation: str = Field(min_length=1, max_length=1000)
    recommendation: str = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def coherent(self):
        if (self.classification in {"NO_IMPACT", "INSUFFICIENT_EVIDENCE"}) != (self.severity == "NOT_APPLICABLE"):
            raise ValueError("Impact and severity disagree")
        return self


class Evidence(BaseModel):
    chunk_id: str
    document_id: str
    version_id: str
    document_title: str
    passage_id: str
    page_number: int | None
    section_heading: str | None
    start: int
    end: int
    excerpt: str


class Finding(BaseModel):
    id: str
    change_id: str
    candidate_document_id: str | None = None
    candidate_version_id: str | None = None
    affected_document_id: str | None = None
    affected_version_id: str | None = None
    affected_document_title: str | None = None
    classification: Impact
    severity: Severity
    explanation: str
    recommended_action: str
    evidence: list[Evidence] = Field(default_factory=list)
    evidence_strength: Literal["RULE_SUPPORTED", "SOURCE_VERIFIED", "UNSUPPORTED"]
    citation_verified: bool
    rejection_code: str | None = None
    severity_basis: str | None = None
    severity_support: str | None = None
    review_required: bool = True
    limitations: list[str] = Field(default_factory=list)


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    comparison_id: UUID


class AnalysisStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    comparison_id: str
    status: Literal["queued", "retrieving", "analyzing", "completed", "failed"]
    progress: int
    error: str | None
    created_at: datetime
    updated_at: datetime


class ImpactReport(BaseModel):
    analysis_id: str
    comparison_id: str
    executive_summary: str
    old_version_id: str
    new_version_id: str
    total_changes: int
    meaningful_changes: int
    cosmetic_changes: int
    affected_documents: list[str]
    severity_distribution: dict[str, int]
    findings: list[Finding]
    limitations: list[str]
    model_information: dict
    processing_seconds: float
