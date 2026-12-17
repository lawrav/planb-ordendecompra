from backend.core.exceptions import (
    AuthorizationError,
    BusinessError,
    ResourceNotFoundError,
    ValidationError,
)


class PurchaseOrderNotFoundError(ResourceNotFoundError):
    def __init__(self, purchase_order_id: int) -> None:
        super().__init__(resource_id=purchase_order_id, resource_name="purchase_order")


class CatalogEntryNotFoundError(ResourceNotFoundError):
    """A catalog reference (supplier, end user, payment term...) does not exist."""

    def __init__(self, catalog_name: str, catalog_id: int) -> None:
        self.catalog_name = catalog_name
        self.catalog_id = catalog_id
        super().__init__(resource_id=catalog_id, resource_name=catalog_name)


class CatalogEntryAlreadyExistsError(BusinessError):
    """A catalog entry with the same tax id is already registered."""

    def __init__(self, catalog_name: str, tax_id: str) -> None:
        self.catalog_name = catalog_name
        self.tax_id = tax_id
        super().__init__(
            code="catalog_entry_already_exists",
            message=(
                f"El RFC {tax_id} ya está registrado en el catálogo de {catalog_name}."
            ),
        )


class InvalidModelYearError(ValidationError):
    def __init__(self, model_year: int, minimum_year: int) -> None:
        self.model_year = model_year
        self.minimum_year = minimum_year
        super().__init__(
            field="item.modelYear",
            message=(
                f"El año modelo {model_year} es anterior a {minimum_year}; "
                "admite como máximo diez años hacia atrás."
            ),
        )


class DiscountExceedsSubtotalError(BusinessError):
    def __init__(self) -> None:
        super().__init__(code="discount_exceeds_subtotal")


class PurchaseOrderAccessDeniedError(AuthorizationError):
    def __init__(self) -> None:
        super().__init__("No tienes permiso para consultar esta orden de compra")


class ImageDownloadError(BusinessError):
    """The logo or the equipment picture could not be downloaded from its web link."""

    def __init__(self, url: str) -> None:
        self.url = url
        super().__init__(code="image_download_failed")
