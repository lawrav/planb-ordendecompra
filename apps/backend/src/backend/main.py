import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError as PydanticValidationError

from backend.core.config import settings
from backend.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    BusinessError,
    ResourceNotFoundError,
    ValidationError,
)
from backend.core.health import router as health_router
from backend.core.logging import configure_logging, log
from backend.core.middleware import RequestIDMiddleware
from backend.core.migrations import upgrade_schema_to_head
from backend.core.models import problem_response
from backend.core.spa import register_spa
from backend.core.version import APP_VERSION
from backend.db.session import SessionLocal, engine
from backend.modules.purchase_orders.router import router as purchase_orders_router
from backend.modules.users.bootstrap import ensure_admin_user, ensure_roles
from backend.modules.users.router import router as users_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    if settings.run_migrations_on_startup:
        # Alembic uses asyncio.run internally, so it runs in a separate thread to avoid
        # clashing with FastAPI's already running event loop.
        await asyncio.to_thread(upgrade_schema_to_head)
        log.info("schema.migrated")
    async with SessionLocal() as session:
        await ensure_roles(session)
        await ensure_admin_user(session)
        await session.commit()
    log.info("app.startup")
    yield
    await engine.dispose()
    log.info("app.shutdown")


app = FastAPI(title="Backend", version=APP_VERSION, lifespan=lifespan)

app.add_middleware(RequestIDMiddleware)
# Compresses responses (the SPA bundle goes from ~318 kB to ~100 kB). Added
# after RequestID so that it is the outermost layer.
app.add_middleware(GZipMiddleware)

# The /api prefix reserves all other routes for the SPA served as static files.
app.include_router(users_router, prefix="/api")
app.include_router(purchase_orders_router, prefix="/api")
app.include_router(health_router, prefix="/api")


@app.exception_handler(PydanticValidationError)
@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(
    request: Request, exc: RequestValidationError | PydanticValidationError
) -> JSONResponse:
    errors = [
        {"field": ".".join(str(part) for part in error["loc"]), "message": error["msg"]}
        for error in exc.errors()
    ]
    log.warning(
        "request_validation_error",
        path=str(request.url),
        errors=errors,
    )
    return problem_response(
        request,
        status_code=400,
        title="Request Validation Failed",
        detail="One or more fields failed validation.",
        type_="urn:problem-type:validation-error",
        errors=errors,
    )


@app.exception_handler(ValidationError)
async def custom_validation_error_handler(
    request: Request, exc: ValidationError
) -> JSONResponse:
    log.warning(
        "custom_validation_error",
        path=str(request.url),
        field=exc.field,
        message=exc.message,
    )
    return problem_response(
        request,
        status_code=400,
        title="Request Validation Failed",
        detail=exc.message,
        type_="urn:problem-type:validation-error",
        errors=[{"field": exc.field, "message": exc.message}],
    )


@app.exception_handler(ResourceNotFoundError)
async def resource_not_found_handler(
    request: Request, exc: ResourceNotFoundError
) -> JSONResponse:
    log.warning(
        "resource_not_found",
        path=str(request.url),
        resource=exc.resource_name,
        id=str(exc.resource_id),
    )
    return problem_response(
        request,
        status_code=404,
        title="Resource Not Found",
        detail=str(exc),
        type_="urn:problem-type:resource-not-found",
        resource=exc.resource_name,
        id=str(exc.resource_id),
    )


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError) -> JSONResponse:
    log.warning("business_error", path=str(request.url), code=exc.code)
    return problem_response(
        request,
        status_code=412,
        title="Business Rule Violation",
        detail=str(exc),
        type_="urn:problem-type:business-error",
        code=exc.code,
    )


@app.exception_handler(AuthenticationError)
async def authentication_error_handler(
    request: Request, exc: AuthenticationError
) -> JSONResponse:
    log.warning("authentication_error", path=str(request.url), detail=str(exc))
    response = problem_response(
        request,
        status_code=401,
        title="Authentication Failed",
        detail=str(exc),
        type_="urn:problem-type:authentication-error",
    )
    response.headers["WWW-Authenticate"] = "Bearer"
    return response


@app.exception_handler(AuthorizationError)
async def authorization_error_handler(
    request: Request, exc: AuthorizationError
) -> JSONResponse:
    log.warning("authorization_error", path=str(request.url), detail=str(exc))
    return problem_response(
        request,
        status_code=403,
        title="Authorization Failed",
        detail=str(exc),
        type_="urn:problem-type:authorization-error",
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Last line of defense: never expose internal error details to the client.
    log.error("unhandled_exception", path=str(request.url), exc_info=exc)
    return problem_response(
        request,
        status_code=500,
        title="Internal Server Error",
        detail="An unexpected error occurred while processing the request.",
        type_="urn:problem-type:internal-server-error",
    )


# The frontend build (Vite) is copied here in the Docker image; in local dev this
# folder may not exist and the SPA is simply not served. It is registered last so
# the fallback does not shadow any API route.
_STATIC_DIR = Path(__file__).resolve().parent / "static"

if _STATIC_DIR.is_dir():
    register_spa(app, _STATIC_DIR)
