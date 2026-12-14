import pytest
from pydantic import ValidationError

from backend.modules.users.schemas import UserCreateRequest, UserUpdateRequest


def _create_payload(**overrides: object) -> dict[str, object]:
    return {"username": "jdoe", "password": "s3cr3tpass", **overrides}


def test_create_request_accepts_valid_data() -> None:
    request = UserCreateRequest.model_validate(_create_payload(username="j.doe-01_x"))

    assert request.username == "j.doe-01_x"


@pytest.mark.parametrize("username", ["ab", "a" * 31, "-jdoe", "j doe", "jdoe!", ""])
def test_create_request_rejects_invalid_username(username: str) -> None:
    with pytest.raises(ValidationError):
        UserCreateRequest.model_validate(_create_payload(username=username))


@pytest.mark.parametrize(
    "password", ["short1", "onlyletters", "12345678", "has space1", "a1" * 37]
)
def test_create_request_rejects_invalid_password(password: str) -> None:
    with pytest.raises(ValidationError):
        UserCreateRequest.model_validate(_create_payload(password=password))


def test_update_request_validates_password_only_when_present() -> None:
    assert UserUpdateRequest.model_validate({}).password is None

    with pytest.raises(ValidationError):
        UserUpdateRequest.model_validate({"password": "onlyletters"})
