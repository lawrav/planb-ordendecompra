from backend.core.security import TokenPayload, has_permission


def _token(permissions: list[str]) -> TokenPayload:
    return TokenPayload(
        user_id=1, username="admin", roles=["admin"], permissions=permissions
    )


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
