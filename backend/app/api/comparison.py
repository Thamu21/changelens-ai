from uuid import UUID
from fastapi import APIRouter, Request

from app.schemas.comparison import CompareRequest, ComparisonResponse

router = APIRouter()


@router.post("/documents/{document_id}/compare", response_model=ComparisonResponse)
def compare_versions(document_id: UUID, body: CompareRequest, request: Request):
    return request.app.state.comparisons.run(str(document_id),str(body.old_version_id),str(body.new_version_id),body.semantic)


@router.get("/comparisons/{comparison_id}", response_model=ComparisonResponse)
def get_comparison(comparison_id: UUID, request: Request):
    return request.app.state.comparisons.get(str(comparison_id))
