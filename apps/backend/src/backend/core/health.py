"""Health probe for platform healthchecks (Railway, Docker, etc.)."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.logging import log
from backend.core.models import CoreModel, problem_response
from backend.core.version import APP_VERSION
from backend.db.session import get_db

router = APIRouter(tags=["health"])

SessionDep = Annotated[AsyncSession, Depends(get_db)]


class HealthResponse(CoreModel):
    status: Literal["ok"]
    version: str


@router.get("/health", response_model=HealthResponse)
async def health_check(
    request: Request, session: SessionDep
) -> HealthResponse | JSONResponse:
    """200 if the API can reach the database; 503 if the dependency is down."""
    try:
        await session.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        log.error("health.database_unreachable", exc_info=exc)
        return problem_response(
            request,
            status_code=503,
            title="Service Unavailable",
            detail="The database is not reachable.",
            type_="urn:problem-type:service-unavailable",
        )
    return HealthResponse(status="ok", version=APP_VERSION)
