from dataclasses import replace
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from backend.core.logging import log
from backend.core.models import PaginationParams
from backend.core.security import has_permission
from backend.modules.purchase_orders.dependencies import (
    CatalogServiceDep,
    CatalogsListDep,
    CatalogsManageDep,
    CurrentTokenDep,
    PurchaseOrderCreateDep,
    PurchaseOrderDeleteDep,
    PurchaseOrderListDep,
    PurchaseOrderPdfServiceDep,
    PurchaseOrderServiceDep,
    PurchaseOrderUpdateDep,
)
from backend.modules.purchase_orders.domain.models import PurchaseOrderStatus
from backend.modules.purchase_orders.schemas import (
    AdvisorListResponse,
    AssetTypeListResponse,
    BillingEntityCreateRequest,
    BillingEntityListResponse,
    BillingEntityResponse,
    BillingEntityUpdateRequest,
    CfdiUsageListResponse,
    CompanyExecutiveListResponse,
    EndUserListResponse,
    PaymentMethodListResponse,
    PaymentTermListResponse,
    PurchaseOrderCreateRequest,
    PurchaseOrderPageResponse,
    PurchaseOrderResponse,
    PurchaseOrderUpdateRequest,
    SupplierCreateRequest,
    SupplierListResponse,
    SupplierResponse,
    SupplierUpdateRequest,
    TaxRegimeListResponse,
)

router = APIRouter(tags=["purchase_orders"])

PDF_MEDIA_TYPE = "application/pdf"


@router.get("/suppliers", response_model=SupplierListResponse)
async def list_suppliers(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> SupplierListResponse:
    log.info("purchase_order.catalog.suppliers.request", q=q)
    suppliers = await service.list_suppliers(q)
    return SupplierListResponse.from_domain(suppliers)


@router.post(
    "/suppliers",
    response_model=SupplierResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_supplier(
    payload: SupplierCreateRequest,
    service: CatalogServiceDep,
    _token: CatalogsManageDep,
) -> SupplierResponse:
    log.info("purchase_order.catalog.suppliers.create.request", tax_id=payload.tax_id)
    supplier = await service.create_supplier(payload.to_domain())
    return SupplierResponse.from_domain(supplier)


@router.put("/suppliers/{supplier_id}", response_model=SupplierResponse)
async def update_supplier(
    supplier_id: int,
    payload: SupplierUpdateRequest,
    service: CatalogServiceDep,
    _token: CatalogsManageDep,
) -> SupplierResponse:
    log.info(
        "purchase_order.catalog.suppliers.update.request",
        supplier_id=supplier_id,
    )
    supplier = await service.update_supplier(payload.to_domain(supplier_id))
    return SupplierResponse.from_domain(supplier)


@router.get("/billing-entities", response_model=BillingEntityListResponse)
async def list_billing_entities(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> BillingEntityListResponse:
    log.info("purchase_order.catalog.billing_entities.request", q=q)
    entities = await service.list_billing_entities(q)
    return BillingEntityListResponse.from_domain(entities)


@router.post(
    "/billing-entities",
    response_model=BillingEntityResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_billing_entity(
    payload: BillingEntityCreateRequest,
    service: CatalogServiceDep,
    _token: CatalogsManageDep,
) -> BillingEntityResponse:
    log.info(
        "purchase_order.catalog.billing_entities.create.request", tax_id=payload.tax_id
    )
    entity = await service.create_billing_entity(payload.to_domain())
    return BillingEntityResponse.from_domain(entity)


@router.put(
    "/billing-entities/{billing_entity_id}", response_model=BillingEntityResponse
)
async def update_billing_entity(
    billing_entity_id: int,
    payload: BillingEntityUpdateRequest,
    service: CatalogServiceDep,
    _token: CatalogsManageDep,
) -> BillingEntityResponse:
    log.info(
        "purchase_order.catalog.billing_entities.update.request",
        billing_entity_id=billing_entity_id,
    )
    entity = await service.update_billing_entity(payload.to_domain(billing_entity_id))
    return BillingEntityResponse.from_domain(entity)


@router.get("/end-users", response_model=EndUserListResponse)
async def list_end_users(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> EndUserListResponse:
    log.info("purchase_order.catalog.end_users.request", q=q)
    end_users = await service.list_end_users(q)
    return EndUserListResponse.from_domain(end_users)


@router.get("/advisors", response_model=AdvisorListResponse)
async def list_advisors(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> AdvisorListResponse:
    log.info("purchase_order.catalog.advisors.request", q=q)
    advisors = await service.list_advisors(q)
    return AdvisorListResponse.from_domain(advisors)


@router.get("/company-executives", response_model=CompanyExecutiveListResponse)
async def list_company_executives(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> CompanyExecutiveListResponse:
    log.info("purchase_order.catalog.company_executives.request", q=q)
    executives = await service.list_company_executives(q)
    return CompanyExecutiveListResponse.from_domain(executives)


@router.get("/payment-methods", response_model=PaymentMethodListResponse)
async def list_payment_methods(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
) -> PaymentMethodListResponse:
    log.info("purchase_order.catalog.payment_methods.request")
    methods = await service.list_payment_methods()
    return PaymentMethodListResponse.from_domain(methods)


@router.get("/payment-terms", response_model=PaymentTermListResponse)
async def list_payment_terms(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
) -> PaymentTermListResponse:
    log.info("purchase_order.catalog.payment_terms.request")
    terms = await service.list_payment_terms()
    return PaymentTermListResponse.from_domain(terms)


@router.get("/cfdi-usages", response_model=CfdiUsageListResponse)
async def list_cfdi_usages(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
) -> CfdiUsageListResponse:
    log.info("purchase_order.catalog.cfdi_usages.request")
    usages = await service.list_cfdi_usages()
    return CfdiUsageListResponse.from_domain(usages)


@router.get("/tax-regimes", response_model=TaxRegimeListResponse)
async def list_tax_regimes(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
) -> TaxRegimeListResponse:
    log.info("purchase_order.catalog.tax_regimes.request")
    regimes = await service.list_tax_regimes()
    return TaxRegimeListResponse.from_domain(regimes)


@router.get("/asset-types", response_model=AssetTypeListResponse)
async def list_asset_types(
    service: PurchaseOrderServiceDep,
    _token: CatalogsListDep,
) -> AssetTypeListResponse:
    log.info("purchase_order.catalog.asset_types.request")
    asset_types = await service.list_asset_types()
    return AssetTypeListResponse.from_domain(asset_types)


@router.post(
    "/purchase-orders",
    response_model=PurchaseOrderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_purchase_order(
    payload: PurchaseOrderCreateRequest,
    service: PurchaseOrderServiceDep,
    token: PurchaseOrderCreateDep,
) -> PurchaseOrderResponse:
    log.info(
        "purchase_order.create.request",
        end_user_tax_id=payload.end_user_tax_id,
        user_id=token.user_id,
    )
    command = payload.to_domain(
        requested_by_user_id=token.user_id,
        # The order keeps the name of the person who captured it: it is the one
        # that the official PDF prints in the signature block.
        requested_by_name=token.full_name or token.username,
    )
    # The contract number is assigned by the administrator.
    if "admin" not in token.roles:
        command = replace(command, data=replace(command.data, contract_number=None))
    order = await service.create(command)
    return PurchaseOrderResponse.from_domain(order)


@router.put(
    "/purchase-orders/{purchase_order_id}", response_model=PurchaseOrderResponse
)
async def update_purchase_order(
    purchase_order_id: int,
    payload: PurchaseOrderUpdateRequest,
    service: PurchaseOrderServiceDep,
    _token: PurchaseOrderUpdateDep,
) -> PurchaseOrderResponse:
    log.info(
        "purchase_order.update.request",
        purchase_order_id=purchase_order_id,
        status=payload.status.value,
    )
    order = await service.update(payload.to_domain(purchase_order_id))
    return PurchaseOrderResponse.from_domain(order)


@router.delete(
    "/purchase-orders/{purchase_order_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_purchase_order(
    purchase_order_id: int,
    service: PurchaseOrderServiceDep,
    _token: PurchaseOrderDeleteDep,
) -> None:
    log.info("purchase_order.delete.request", purchase_order_id=purchase_order_id)
    await service.delete(purchase_order_id)


@router.get("/purchase-orders", response_model=PurchaseOrderPageResponse)
async def list_purchase_orders(
    service: PurchaseOrderServiceDep,
    _token: PurchaseOrderListDep,
    pagination: Annotated[PaginationParams, Depends()],
    q: Annotated[
        str | None,
        Query(
            max_length=100,
            description="Busca por número de orden, número de contrato o cliente final.",
        ),
    ] = None,
    status_filter: Annotated[
        PurchaseOrderStatus | None,
        Query(alias="status", description="Filtra por estatus de la orden."),
    ] = None,
) -> PurchaseOrderPageResponse:
    log.info("purchase_order.list.request", q=q, page=pagination.page)
    result = await service.list_orders(
        query=q, status=status_filter, pagination=pagination
    )
    return PurchaseOrderPageResponse.from_domain(result)


@router.get(
    "/purchase-orders/{purchase_order_id}", response_model=PurchaseOrderResponse
)
async def get_purchase_order(
    purchase_order_id: int,
    service: PurchaseOrderServiceDep,
    token: CurrentTokenDep,
) -> PurchaseOrderResponse:
    log.info("purchase_order.get.request", purchase_order_id=purchase_order_id)
    order = await service.get(
        purchase_order_id,
        can_find=has_permission(token, "purchase_orders:find"),
        user_id=token.user_id,
    )
    return PurchaseOrderResponse.from_domain(order)


@router.get("/purchase-orders/{purchase_order_id}/pdf")
async def download_purchase_order_pdf(
    purchase_order_id: int,
    service: PurchaseOrderServiceDep,
    pdf_service: PurchaseOrderPdfServiceDep,
    token: CurrentTokenDep,
) -> Response:
    log.info("purchase_order.pdf.request", purchase_order_id=purchase_order_id)
    order = await service.get(
        purchase_order_id,
        can_find=has_permission(token, "purchase_orders:find"),
        user_id=token.user_id,
    )
    document = await pdf_service.render(order)
    filename = f"orden-compra-{order.order_number}.pdf"
    return Response(
        content=document,
        media_type=PDF_MEDIA_TYPE,
        headers={"Content-Disposition": f'inline; filename="{filename}"'},
    )
