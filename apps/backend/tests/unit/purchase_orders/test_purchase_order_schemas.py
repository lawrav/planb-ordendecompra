from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.modules.purchase_orders.schemas import (
    PurchaseOrderCreateRequest,
    PurchaseOrderItemRequest,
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
        "orderNumber": "531",
        "issuedOn": "2026-09-11",
        "scheduledPaymentDate": "2026-09-17",
        "status": "draft",
        "endUserId": 1,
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

    assert request.order_number == "531"
    assert request.issued_on == date(2026, 9, 11)
    assert request.item.unit_price == Decimal("5300000.00")


def test_create_request_strips_the_order_number() -> None:
    request = PurchaseOrderCreateRequest.model_validate(_payload(orderNumber="  531  "))

    assert request.order_number == "531"


def test_create_request_rejects_blank_order_number() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderCreateRequest.model_validate(_payload(orderNumber="   "))


def test_create_request_defaults_the_discount_to_zero() -> None:
    request = PurchaseOrderCreateRequest.model_validate(_payload())

    assert request.discount == Decimal("0.00")


def test_create_request_defaults_the_status_to_draft() -> None:
    payload = _payload()
    payload.pop("status")

    request = PurchaseOrderCreateRequest.model_validate(payload)

    assert request.status.value == "draft"


def test_create_request_rejects_unknown_status() -> None:
    with pytest.raises(ValidationError):
        PurchaseOrderCreateRequest.model_validate(_payload(status="approved"))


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
