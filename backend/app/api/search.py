from uuid import UUID

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field, field_validator

router = APIRouter()


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=20)
    document_id: UUID | None = None

    @field_validator("query")
    @classmethod
    def nonempty(cls, value):
        if not value.strip():
            raise ValueError("Query cannot be blank")
        return value.strip()


class SearchHit(BaseModel):
    chunk_id: str
    document_id: str
    document_title: str
    version_id: str
    passage_id: str
    page_number: int | None
    section_heading: str | None
    start: int
    end: int
    text: str
    similarity: float


class SearchResponse(BaseModel):
    results: list[SearchHit]
    limitation: str = "Results cover indexed active versions only. Similarity is not calibrated confidence; no matches do not prove no relationship."


class IndexStatus(BaseModel):
    version_id: str
    status: str
    chunk_count: int
    reused: bool | None = None
    error: str | None = None


@router.post("/versions/{version_id}/index", response_model=IndexStatus)
def index_version(version_id: UUID, request: Request):
    return request.app.state.retrieval.index(str(version_id))


@router.get("/versions/{version_id}/index", response_model=IndexStatus)
def index_status(version_id: UUID, request: Request):
    return request.app.state.retrieval.status(str(version_id))


@router.post("/search", response_model=SearchResponse)
def search(body: SearchRequest, request: Request):
    results = request.app.state.retrieval.search(body.query, body.top_k, str(body.document_id) if body.document_id else None)
    return SearchResponse(results=results)
