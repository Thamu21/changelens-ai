"""ASGI application factory: database resources exist only during lifespan."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException

from app import __version__
from app.api.health import router
from app.api.documents import router as document_router
from app.api.search import router as search_router
from app.api.comparison import router as comparison_router
from app.services.comparison import ComparisonService
from app.api.impact import router as impact_router
from app.api.dashboard import router as dashboard_router
from app.services.impact import ImpactService
from app.intelligence.ollama import OllamaClient
from app.core.config import PROJECT_ROOT, Settings
from app.core.logging import configure_logging
from app.core.upload_limit import UploadLimitMiddleware
from app.services.documents import DocumentService
from app.retrieval.service import RetrievalService
from app.database.connection import create_database_engine, create_session_factory, initialize_database

logger = logging.getLogger("changelens.lifecycle")


def create_app(settings: Settings | None = None, *, api_prefix: str = "") -> FastAPI:
    settings = settings if settings is not None else Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        configure_logging(settings.log_level)
        settings.data_dir.mkdir(parents=True, exist_ok=True)
        engine = create_database_engine(settings.database_path)
        try:
            initialize_database(engine)
            app.state.engine = engine
            app.state.session_factory = create_session_factory(engine)
            app.state.documents = DocumentService(settings, app.state.session_factory)
            app.state.documents.recover_interrupted()
            app.state.retrieval = RetrievalService(settings, app.state.documents)
            app.state.retrieval.recover_interrupted()
            app.state.documents.index_cleanup = app.state.retrieval.delete_vectors
            app.state.comparisons = ComparisonService(app.state.documents, app.state.retrieval.embedder, settings)
            app.state.analyses = ImpactService(settings, app.state.documents, app.state.comparisons, app.state.retrieval, OllamaClient(settings))
            # A single validated selector prevents unmeasured partial combinations.
            portfolio = settings.architecture == "portfolio_candidate"
            app.state.comparisons.experimental_priority4 = portfolio
            app.state.analyses.experimental_hybrid_classification = portfolio
            app.state.analyses.experimental_staged_impact = portfolio
            app.state.analyses.experimental_entailment_gate = portfolio
            app.state.analyses.recover()
            def cleanup(document_id):
                app.state.analyses.invalidate_document(document_id)
                app.state.retrieval.delete_vectors(document_id)
            app.state.documents.index_cleanup = cleanup
            logger.info("Backend initialized")
            yield
        finally:
            if hasattr(app.state, "analyses"):
                app.state.analyses.close()
            engine.dispose()
            logger.info("Database connections closed")

    app = FastAPI(title="ChangeLens AI", version=__version__, lifespan=lifespan)
    app.state.settings = settings
    app.add_middleware(UploadLimitMiddleware, max_bytes=settings.max_upload_bytes + 65536)
    app.add_middleware(
        CORSMiddleware, allow_origins=settings.cors_origins,
        allow_credentials=False, allow_methods=["GET", "POST", "DELETE"], allow_headers=["Content-Type"],
    )

    @app.exception_handler(HTTPException)
    async def http_error(_request: Request, exc: HTTPException):
        return JSONResponse(status_code=exc.status_code, headers=exc.headers, content={
            "error": {"code": f"http_{exc.status_code}", "message": str(exc.detail)},
        })

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, _exc: RequestValidationError):
        return JSONResponse(status_code=422, content={
            "error": {"code": "validation_error", "message": "Request validation failed"},
        })

    @app.exception_handler(Exception)
    async def unexpected_error(_request: Request, _exc: Exception):
        logger.error("Unhandled request error")
        return JSONResponse(status_code=500, content={
            "error": {"code": "internal_error", "message": "An unexpected error occurred"},
        })

    for api_router in (router, document_router, search_router, comparison_router, impact_router, dashboard_router):
        app.include_router(api_router, prefix=api_prefix)
    return app


def create_local_app(settings: Settings | None = None, *, frontend_dist: Path | None = None) -> FastAPI:
    """Serve the existing production build and API from one localhost process."""
    dist = (frontend_dist or PROJECT_ROOT / "frontend" / "dist").resolve()
    index = dist / "index.html"
    assets = dist / "assets"
    if not index.is_file() or not assets.is_dir():
        raise RuntimeError(f"Production frontend build is missing at {dist}; run npm run build in frontend")

    app = create_app(settings, api_prefix="/api")
    app.include_router(router)  # Keep /health for the existing startup and monitoring commands.
    app.mount("/assets", StaticFiles(directory=assets), name="assets")

    @app.get("/{page_path:path}", include_in_schema=False)
    def frontend_page(page_path: str):
        # React handles page routes. API mistakes and missing files must remain 404s.
        if page_path == "api" or page_path.startswith("api/") or "." in page_path:
            raise HTTPException(status_code=404, detail="Not found")
        return FileResponse(index, media_type="text/html", headers={"Cache-Control": "no-store"})

    return app
