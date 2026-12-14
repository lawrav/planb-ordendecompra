from collections.abc import AsyncIterator
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI

from backend.core.spa import register_spa


@pytest.fixture
def static_dir(tmp_path: Path) -> Path:
    static = tmp_path / "static"
    (static / "assets").mkdir(parents=True)
    (static / "index.html").write_text("<html>spa</html>", encoding="utf-8")
    (static / "favicon.svg").write_text("<svg/>", encoding="utf-8")
    (static / "assets" / "index-abc123.js").write_text(
        "console.log(1)", encoding="utf-8"
    )
    # Outside the static directory: must never be served.
    (tmp_path / "secret.txt").write_text("secret", encoding="utf-8")
    return static


@pytest.fixture
async def client(static_dir: Path) -> AsyncIterator[httpx.AsyncClient]:
    app = FastAPI()

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    register_spa(app, static_dir)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as client:
        yield client


async def test_root_returns_index_html(client: httpx.AsyncClient) -> None:
    response = await client.get("/")

    assert response.status_code == 200
    assert response.text == "<html>spa</html>"
    assert response.headers["cache-control"] == "no-cache"


async def test_client_route_falls_back_to_index_html(client: httpx.AsyncClient) -> None:
    response = await client.get("/dashboard")

    assert response.status_code == 200
    assert response.text == "<html>spa</html>"


async def test_public_file_is_served(client: httpx.AsyncClient) -> None:
    response = await client.get("/favicon.svg")

    assert response.status_code == 200
    assert response.text == "<svg/>"
    assert response.headers["content-type"] == "image/svg+xml"
    assert response.headers["cache-control"] == "no-cache"


async def test_hashed_asset_is_served_as_immutable(client: httpx.AsyncClient) -> None:
    response = await client.get("/assets/index-abc123.js")

    assert response.status_code == 200
    assert response.text == "console.log(1)"
    assert response.headers["cache-control"] == "public, max-age=31536000, immutable"


async def test_api_route_takes_precedence_over_fallback(
    client: httpx.AsyncClient,
) -> None:
    response = await client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_unknown_api_route_returns_problem_json(
    client: httpx.AsyncClient,
) -> None:
    response = await client.get("/api/unknown")

    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["title"] == "Not Found"


async def test_path_traversal_falls_back_to_index_html(
    client: httpx.AsyncClient,
) -> None:
    response = await client.get("/%2e%2e/secret.txt")

    assert response.status_code == 200
    assert response.text == "<html>spa</html>"
