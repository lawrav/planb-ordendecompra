from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.modules.purchase_orders.schemas import (
    PurchaseOrderCreateRequest,
    PurchaseOrderItemRequest,
    PurchaseOrderUpdateRequest,
)


def _item(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "brand": "LAND ROVER",
        "model": "DEFENDER",
        "version": "110 L663 4.4 V8 P8S AWD 5DR SWB OCTA",
        "modelYear": 2026,
        "color": "Sargasso Blue",
        "serialNumber": "SALEA7B92T2636850",
        "equipment": "El propio de la versión",
        "imageUrl": "https://example.com/defender.jpg",
        "quantity": 1,
        "unitPrice": "5300000.00",
    }
    values.update(overrides)
    return values


def _payload(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "issuedOn": "2026-09-11",
        "scheduledPaymentDate": "2026-09-17",
        "contractNumber": "26009",
        "endUserName": "VICTOR MANUEL GUERRERO GONZALEZ",
        "endUserTaxId": "GUGV720701FB8",
        "endUserPersonType": "PFAE",
        "supplierId": 1,
        "billingEntityId": 1,
        "assetTypeId": 1,
        "paymentMethodId": 1,
        "paymentTermId": 1,
        "cfdiUsageId": 1,
        "item": _item(),
    }
    values.update(overrides)
    return values


def test_create_request_accepts_valid_data() -> None:
    request = PurchaseOrderCreateRequest.model_validate(_payload())

    assert request.issued_on == date(2026, 9, 11)
    assert request.contract_number == "26009"
    assert request.end_user_name == "VICTOR MANUEL GUERRERO GONZALEZ"
    assert request.end_user_person_type.value == "PFAE"
    assert request.item.unit_price == Decimal("5300000.00")


def test_create_request_strips_the_contract_number() -> None:
    request = PurchaseOrderCreateRequest.model_validate(
        _payload(contractNumber="  26009  ")
    )

    assert request.contract_number == "26009"


def test_create_request_accepts_an_empty_contract_number() -> None:
    request = PurchaseOrderCreateRequest.model_validate(_payload(contractNumber="   "))

    assert request.contract_number is None


def test_create_request_does_not_accept_the_order_number() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderCreateRequest.model_validate(_payload(orderNumber="531"))


def test_create_request_defaults_the_discount_to_zero() -> None:
    request = PurchaseOrderCreateRequest.model_validate(_payload())

    assert request.discount == Decimal("0.00")


def test_create_request_does_not_accept_the_status() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderCreateRequest.model_validate(_payload(status="authorized"))


def test_update_request_requires_the_status() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderUpdateRequest.model_validate(_payload())


def test_update_request_accepts_the_status() -> None:
    request = PurchaseOrderUpdateRequest.model_validate(_payload(status="authorized"))

    assert request.status.value == "authorized"


@pytest.mark.parametrize(
    "field",
    [
        "brand",
        "model",
        "version",
        "modelYear",
        "color",
        "serialNumber",
        "equipment",
        "imageUrl",
        "quantity",
        "unitPrice",
    ],
)
def test_item_requires_every_field(field: str) -> None:
    item = _item()
    item.pop(field)

    with pytest.raises(ValidationError):
        PurchaseOrderItemRequest.model_validate(item)


def test_item_rejects_a_non_http_image_url() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderItemRequest.model_validate(
            _item(imageUrl="ftp://example.com/a.jpg")
        )


def test_item_rejects_a_non_positive_quantity() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderItemRequest.model_validate(_item(quantity=0))


def test_item_rejects_a_non_positive_unit_price() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderItemRequest.model_validate(_item(unitPrice="0.00"))


def test_create_request_rejects_extra_fields() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderCreateRequest.model_validate(_payload(unknown="value"))
