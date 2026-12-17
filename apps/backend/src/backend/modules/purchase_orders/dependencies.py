from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.security import (
    CurrentTokenDep,  # noqa: F401 (re-exported for routers)
    TokenPayload,
    authorize,
)
from backend.db.session import get_db
from backend.modules.purchase_orders.catalog_service import CatalogService
from backend.modules.purchase_orders.pdf.assets import RemoteImageFetcher
from backend.modules.purchase_orders.pdf.renderer import OrderPdfRenderer
from backend.modules.purchase_orders.pdf.service import PurchaseOrderPdfService
from backend.modules.purchase_orders.repository import (
    CatalogRepository,
    PurchaseOrderRepository,
)
from backend.modules.purchase_orders.service import PurchaseOrderService

SessionDep = Annotated[AsyncSession, Depends(get_db)]


def get_catalog_repository(session: SessionDep) -> CatalogRepository:
    return CatalogRepository(session)


CatalogRepositoryDep = Annotated[CatalogRepository, Depends(get_catalog_repository)]


def get_catalog_service(
    catalog_repository: CatalogRepositoryDep,
) -> CatalogService:
    return CatalogService(catalog_repository)


CatalogServiceDep = Annotated[CatalogService, Depends(get_catalog_service)]


def get_purchase_order_repository(session: SessionDep) -> PurchaseOrderRepository:
    return PurchaseOrderRepository(session)


PurchaseOrderRepositoryDep = Annotated[
    PurchaseOrderRepository, Depends(get_purchase_order_repository)
]


def get_purchase_order_service(
    repository: PurchaseOrderRepositoryDep,
    catalog_repository: CatalogRepositoryDep,
) -> PurchaseOrderService:
    return PurchaseOrderService(repository, catalog_repository)


PurchaseOrderServiceDep = Annotated[
    PurchaseOrderService, Depends(get_purchase_order_service)
]


def get_image_fetcher() -> RemoteImageFetcher:
    return RemoteImageFetcher()


ImageFetcherDep = Annotated[RemoteImageFetcher, Depends(get_image_fetcher)]


def get_purchase_order_pdf_service(
    image_fetcher: ImageFetcherDep,
) -> PurchaseOrderPdfService:
    return PurchaseOrderPdfService(OrderPdfRenderer(), image_fetcher)


PurchaseOrderPdfServiceDep = Annotated[
    PurchaseOrderPdfService, Depends(get_purchase_order_pdf_service)
]

CatalogsListDep = Annotated[
    TokenPayload, Depends(authorize(has_permissions=["catalogs:list"]))
]

CatalogsManageDep = Annotated[
    TokenPayload, Depends(authorize(has_permissions=["catalogs:manage"]))
]

PurchaseOrderCreateDep = Annotated[
    TokenPayload, Depends(authorize(has_permissions=["purchase_orders:create"]))
]

PurchaseOrderListDep = Annotated[
    TokenPayload, Depends(authorize(has_permissions=["purchase_orders:list"]))
]

PurchaseOrderFindDep = Annotated[
    TokenPayload, Depends(authorize(has_permissions=["purchase_orders:find"]))
]

PurchaseOrderUpdateDep = Annotated[
    TokenPayload, Depends(authorize(has_permissions=["purchase_orders:update"]))
]

PurchaseOrderDeleteDep = Annotated[
    TokenPayload, Depends(authorize(has_permissions=["purchase_orders:delete"]))
]
