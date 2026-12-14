"""Serves the static SPA build (Vite) from the FastAPI app itself."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, Response

from backend.core.models import problem_response

# Vite emits content-hashed files under assets/: their names change whenever
# the content changes, so they can be cached forever.
_HASHED_ASSETS_DIR = "assets"
_IMMUTABLE_CACHE_CONTROL = "public, max-age=31536000, immutable"
# index.html and public/ files keep their names across deployments:
# the browser must revalidate them to avoid serving an outdated version.
_REVALIDATE_CACHE_CONTROL = "no-cache"


def register_spa(app: FastAPI, static_dir: Path) -> None:
    """Registers the SPA fallback; must be called after the API routers.

    Any GET/HEAD route outside /api returns the static file if it exists
    (favicon, icons, hashed assets) or index.html otherwise, so React Router
    handles routing on the client.
    """
    static_dir = static_dir.resolve()

    @app.api_route(
        "/{full_path:path}", methods=["GET", "HEAD"], include_in_schema=False
    )
    async def serve_spa(full_path: str, request: Request) -> Response:
        if full_path == "api" or full_path.startswith("api/"):
            return problem_response(
                request,
                status_code=404,
                title="Not Found",
                detail="No API route matches this path.",
                type_="urn:problem-type:route-not-found",
            )

        candidate = (static_dir / full_path).resolve()
        # is_relative_to discards paths with .. that escape the static directory.
        if candidate.is_file() and candidate.is_relative_to(static_dir):
            cache_control = (
                _IMMUTABLE_CACHE_CONTROL
                if candidate.is_relative_to(static_dir / _HASHED_ASSETS_DIR)
                else _REVALIDATE_CACHE_CONTROL
            )
            return FileResponse(candidate, headers={"Cache-Control": cache_control})

        return FileResponse(
            static_dir / "index.html",
            headers={"Cache-Control": _REVALIDATE_CACHE_CONTROL},
        )
