"""Application version exposed by the API.

The source of truth is the `version` field of `apps/backend/pyproject.toml`;
it is read from the installed package metadata so both stay in sync. The
fallback covers runs where the package is not installed (e.g. PYTHONPATH).
"""

from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as package_version

FALLBACK_VERSION = "1.0.0"


def get_app_version() -> str:
    """Return the installed package version or the fallback when unavailable."""
    try:
        return package_version("backend")
    except PackageNotFoundError:
        return FALLBACK_VERSION


APP_VERSION = get_app_version()
