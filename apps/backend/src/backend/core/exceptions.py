class ResourceNotFoundError(Exception):
    """Generic resource not found, identified by id and name."""

    def __init__(self, resource_id: str | int, resource_name: str) -> None:
        self.resource_id = resource_id
        self.resource_name = resource_name
        super().__init__(f"{resource_name} {resource_id} not found")


class BusinessError(Exception):
    """Generic business rule violation, identified by a code."""

    def __init__(self, code: str, message: str | None = None) -> None:
        self.code = code
        super().__init__(message or f"Business rule violation: {code}")


class AuthenticationError(Exception):
    """Invalid credentials, invalid/expired token, or disabled account. -> 401."""


class AuthorizationError(Exception):
    """The caller is authenticated but lacks permission for the action. -> 403."""


class ValidationError(Exception):
    """Custom input validation that Pydantic does not cover by default. -> 400."""

    def __init__(self, field: str, message: str) -> None:
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")
