"""Orchestrates the PDF: downloads the images and assembles the document."""

from backend.core.logging import log
from backend.modules.purchase_orders.domain.models import PurchaseOrder
from backend.modules.purchase_orders.pdf.assets import (
    RemoteImage,
    RemoteImageFetcher,
    load_bundled_logo,
)
from backend.modules.purchase_orders.pdf.renderer import OrderPdfRenderer
from backend.modules.purchase_orders.pdf.template import build_template


class PurchaseOrderPdfService:
    def __init__(
        self,
        renderer: OrderPdfRenderer,
        image_fetcher: RemoteImageFetcher,
    ) -> None:
        self._renderer = renderer
        self._image_fetcher = image_fetcher

    async def render(self, order: PurchaseOrder) -> bytes:
        log.info(
            "purchase_order.pdf.render.start",
            purchase_order_id=order.id,
            order_number=order.order_number,
        )
        template = build_template()
        logo = await self._resolve_logo(template.logo_url)
        product_image = (
            await self._image_fetcher.fetch(order.items[0].image_url)
            if order.items
            else None
        )
        document = self._renderer.render(
            order,
            template,
            logo=logo,
            product_image=product_image,
        )
        log.info(
            "purchase_order.pdf.render.end",
            purchase_order_id=order.id,
            bytes=len(document),
        )
        return document

    async def _resolve_logo(self, logo_url: str) -> RemoteImage | None:
        """The configured link, or the logo that travels with the application."""
        if logo_url:
            logo = await self._image_fetcher.fetch(logo_url)
            if logo is not None:
                return logo
            log.warning("purchase_order.pdf.logo_fallback", reason="download_failed")
        return load_bundled_logo()
