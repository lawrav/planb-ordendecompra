from backend.core.security import (
    TokenPayload,
    create_access_token,
    decode_access_token,
    has_permission,
)


def _token(permissions: list[str]) -> TokenPayload:
    return TokenPayload(
        user_id=1,
        username="Javier",
        full_name="Javier Velázquez",
        roles=["admin"],
        permissions=permissions,
    )


def test_token_carries_the_full_name_of_the_user() -> None:
    token = create_access_token(
        user_id=1,
        username="Javier",
        full_name="Javier Velázquez",
        roles=["admin"],
        permissions=["*"],
    )

    payload = decode_access_token(token)

    assert payload.username == "Javier"
    assert payload.full_name == "Javier Velázquez"
    assert payload.roles == ["admin"]


def test_token_without_a_full_name_keeps_the_username() -> None:
    token = create_access_token(
        user_id=1,
        username="Javier",
        full_name="",
        roles=["admin"],
        permissions=["*"],
    )

    assert decode_access_token(token).full_name == ""


def test_wildcard_grants_every_permission() -> None:
    assert has_permission(_token(["*"]), "purchase_orders:find") is True
    assert has_permission(_token(["*"]), "anything:else") is True


def test_explicit_permission_is_granted() -> None:
    assert (
        has_permission(_token(["purchase_orders:find"]), "purchase_orders:find") is True
    )


def test_missing_permission_is_not_granted() -> None:
    assert has_permission(_token(["catalogs:list"]), "purchase_orders:find") is False
    assert has_permission(_token([]), "purchase_orders:find") is False
