import httpx
from fastapi import FastAPI
from sqlalchemy.exc import SQLAlchemyError

from backend.core.health import router as health_router
from backend.db.session import get_db


class FakeSession:
    """Minimal session: only runs the probe's SELECT 1."""

    def __init__(self, error: Exception | None = None) -> None:
        self._error = error

    async def execute(self, statement: object) -> None:
        if self._error is not None:
            raise self._error


def _client(session: FakeSession) -> httpx.AsyncClient:
    app = FastAPI()
    app.include_router(health_router, prefix="/api")
    app.dependency_overrides[get_db] = lambda: session
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    )


async def test_health_returns_ok_when_database_is_reachable() -> None:
    async with _client(FakeSession()) as client:
        response = await client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_health_returns_503_when_database_is_unreachable() -> None:
    error = SQLAlchemyError("connection refused to postgresql://user:pass@db:5432/app")

    async with _client(FakeSession(error)) as client:
        response = await client.get("/api/health")

    assert response.status_code == 503
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["title"] == "Service Unavailable"
    assert "postgresql" not in response.json()["detail"]
