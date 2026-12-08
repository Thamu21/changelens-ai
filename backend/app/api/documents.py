from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, Query, Request, Response, UploadFile
from starlette.concurrency import run_in_threadpool

from app.schemas.documents import DocumentResponse, VersionResponse, VersionSummary

router = APIRouter()


async def upload(request: Request, file: UploadFile, document_id: str | None, title: str | None):
    try:
        data = await file.read(request.app.state.settings.max_upload_bytes + 1)
        if len(data) > request.app.state.settings.max_upload_bytes:
            raise HTTPException(413, "File exceeds configured upload limit")
        return await run_in_threadpool(request.app.state.documents.ingest, data, file.filename or "", document_id, title)
    finally:
        await file.close()


@router.post("/documents/upload", response_model=VersionResponse, status_code=201)
async def upload_document(request: Request, file: Annotated[UploadFile, File()], title: Annotated[str | None, Form()] = None):
    return await upload(request, file, None, title)


@router.post("/documents/{document_id}/versions", response_model=VersionResponse, status_code=201)
async def upload_version(document_id: UUID, request: Request, file: Annotated[UploadFile, File()]):
    return await upload(request, file, str(document_id), None)


@router.get("/documents", response_model=list[DocumentResponse])
def list_documents(request: Request, offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100), q: str | None = Query(None, max_length=255)):
    return request.app.state.documents.documents(offset, limit, q)


@router.get("/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: UUID, request: Request):
    return request.app.state.documents.document(str(document_id))


@router.get("/documents/{document_id}/versions", response_model=list[VersionSummary])
def get_versions(document_id: UUID, request: Request):
    return request.app.state.documents.versions(str(document_id))


@router.get("/versions/{version_id}", response_model=VersionResponse)
def get_version(version_id: UUID, request: Request):
    return request.app.state.documents.version(str(version_id))


@router.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: UUID, request: Request):
    request.app.state.documents.remove(str(document_id))
    return Response(status_code=204)
