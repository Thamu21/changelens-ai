"""Read-only presentation summaries; existing APIs remain unchanged."""
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel
from sqlalchemy import func, select

from app.models.documents import Document, DocumentVersion
from app.models.retrieval import VersionIndex
from app.models.comparison import Comparison
from app.models.impact import Analysis
from app.schemas.documents import DocumentResponse
from app.schemas.impact import AnalysisStatus, Finding

router=APIRouter()


class ComparisonSummary(BaseModel):
    id: str
    document_id: str
    old_version_id: str
    new_version_id: str
    total_changes: int
    meaningful_changes: int
    cosmetic_changes: int
    semantic: bool
    created_at: datetime


class PriorityFinding(BaseModel):
    analysis_id: str
    finding: Finding


class DashboardResponse(BaseModel):
    documents: int
    versions: int
    ready_version_indexes: int
    comparisons: int
    completed_analyses: int
    running_analyses: int
    recent_documents: list[DocumentResponse]
    recent_analyses: list[AnalysisStatus]
    recent_high_priority: list[PriorityFinding]


@router.get('/comparisons',response_model=list[ComparisonSummary])
def list_comparisons(request:Request,offset:int=Query(0,ge=0),limit:int=Query(50,ge=1,le=100)):
    docs=request.app.state.documents
    with docs.lock,docs.sessions() as s:
        rows=s.scalars(select(Comparison).join(Document,Comparison.document_id==Document.id).where(
            Document.workspace_id=='local',Document.status!='deleting').order_by(Comparison.created_at.desc(),Comparison.id).offset(offset).limit(limit))
        return [ComparisonSummary(**r.summary,created_at=r.created_at) for r in rows]


@router.get('/dashboard',response_model=DashboardResponse)
def dashboard(request:Request):
    docs=request.app.state.documents
    with docs.lock,docs.sessions() as s:
        local=select(Document.id).where(Document.workspace_id=='local',Document.status!='deleting')
        versions=select(DocumentVersion.id).where(DocumentVersion.document_id.in_(local))
        comparisons=select(Comparison.id).where(Comparison.document_id.in_(local))
        jobs=select(Analysis).where(Analysis.comparison_id.in_(comparisons))
        result=dict(
            documents=s.scalar(select(func.count()).select_from(Document).where(Document.id.in_(local))),
            versions=s.scalar(select(func.count()).select_from(DocumentVersion).where(DocumentVersion.id.in_(versions))),
            ready_version_indexes=s.scalar(select(func.count()).select_from(VersionIndex).where(VersionIndex.version_id.in_(versions),VersionIndex.status=='ready')),
            comparisons=s.scalar(select(func.count()).select_from(Comparison).where(Comparison.id.in_(comparisons))),
            completed_analyses=s.scalar(select(func.count()).select_from(Analysis).where(Analysis.comparison_id.in_(comparisons),Analysis.status=='completed')),
            running_analyses=s.scalar(select(func.count()).select_from(Analysis).where(Analysis.comparison_id.in_(comparisons),Analysis.status.in_(['queued','retrieving','analyzing']))),
            recent_documents=[DocumentResponse.model_validate(r) for r in s.scalars(select(Document).where(Document.id.in_(local)).order_by(Document.created_at.desc()).limit(5))],
            recent_analyses=[AnalysisStatus.model_validate(r) for r in s.scalars(jobs.order_by(Analysis.created_at.desc()).limit(5))],
            recent_high_priority=[],
        )
        completed=list(s.scalars(jobs.where(Analysis.status=='completed').order_by(Analysis.created_at.desc()).limit(5)))
    # Never advertise a cached finding whose report fails current provenance checks.
    for job in completed:
        try: report=request.app.state.analyses.report(job.id)
        except HTTPException: continue
        for finding in report.findings:
            if finding.severity=='HIGH' and finding.classification in {'DIRECT_IMPACT','POTENTIAL_IMPACT'}:
                result['recent_high_priority'].append(PriorityFinding(analysis_id=job.id,finding=finding))
    result['recent_high_priority']=result['recent_high_priority'][:5]
    return DashboardResponse(**result)
