import pytest
from pydantic import ValidationError

from backend.modules.purchase_orders.schemas import (
    BillingEntityCreateRequest,
    BillingEntityUpdateRequest,
    SupplierCreateRequest,
    SupplierUpdateRequest,
)


def _address(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "street": "Avenida 5 de Febrero",
        "streetNumber": "9940",
        "neighborhood": "Jurica",
        "postalCode": "76100",
        "city": "Querétaro",
        "state": "Querétaro",
    }
    values.update(overrides)
    return values


def _supplier_payload(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "legalName": "NUEVA MOTORS SAPI DE CV",
        "taxId": "nmo180806abc",
        "address": _address(),
        "phone": "442 522 8797",
        "email": "ventas@nuemotors.com",
        "advisorName": "Ana Torres",
    }
    values.update(overrides)
    return values


def _billing_entity_payload(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "legalName": "Plan B Servicios S.A. de C.V.",
        "taxId": "PBS170428XYZ",
        "taxRegimeId": 1,
        "address": _address(),
        "email": "facturacion@planbarrendadora.com",
    }
    values.update(overrides)
    return values


def test_supplier_request_normalizes_the_tax_id() -> None:
    request = SupplierCreateRequest.model_validate(_supplier_payload())

    assert request.tax_id == "NMO180806ABC"
    assert request.address.country == "México"
    assert request.advisor_name == "Ana Torres"


def test_supplier_request_requires_the_mandatory_fields() -> None:
    with pytest.raises(ValidationError):
        SupplierCreateRequest.model_validate(_supplier_payload(advisorName=""))

    with pytest.raises(ValidationError):
        SupplierCreateRequest.model_validate(_supplier_payload(address=_address(city="")))

    with pytest.raises(ValidationError):
        SupplierCreateRequest.model_validate(_supplier_payload(email="no-es-un-correo"))


def test_supplier_request_accepts_an_optional_phone_and_email() -> None:
    request = SupplierCreateRequest.model_validate(
        _supplier_payload(phone=None, email=None)
    )

    assert request.phone is None
    assert request.email is None


def test_supplier_update_request_keeps_the_identifier_out_of_the_body() -> None:
    request = SupplierUpdateRequest.model_validate(_supplier_payload())

    assert request.to_domain(7).supplier_id == 7


def test_billing_entity_request_normalizes_the_tax_id() -> None:
    request = BillingEntityCreateRequest.model_validate(_billing_entity_payload())

    assert request.tax_id == "PBS170428XYZ"
    assert request.tax_regime_id == 1


def test_billing_entity_request_requires_the_email() -> None:
    with pytest.raises(ValidationError):
        BillingEntityCreateRequest.model_validate(
            _billing_entity_payload(email=None)
        )


def test_billing_entity_update_request_keeps_the_identifier_out_of_the_body() -> None:
    request = BillingEntityUpdateRequest.model_validate(_billing_entity_payload())

    assert request.to_domain(3).billing_entity_id == 3
