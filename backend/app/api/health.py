import logging

from fastapi import APIRouter, Request, Response
from sqlalchemy.exc import SQLAlchemyError

from app import __version__
from app.database.connection import database_is_ready
from app.schemas.health import HealthResponse

router = APIRouter()
logger = logging.getLogger("changelens.health")


@router.get("/health", response_model=HealthResponse, responses={503: {"model": HealthResponse}})
def health(request: Request, response: Response) -> HealthResponse:
    try:
        ready = database_is_ready(request.app.state.engine)
    except SQLAlchemyError:
        logger.warning("Database health check failed")
        ready = False
    if not ready:
        response.status_code = 503
    return HealthResponse(
        status="ok" if ready else "degraded", version=__version__,
        database="ok" if ready else "unavailable",
    )
