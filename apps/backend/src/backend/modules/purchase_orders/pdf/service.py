"""Orchestrates the PDF: downloads the images and assembles the document."""

from datetime import UTC, datetime

from backend.core.logging import log
from backend.modules.purchase_orders.domain.models import PurchaseOrder
from backend.modules.purchase_orders.pdf.assets import RemoteImageFetcher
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
        logo = (
            await self._image_fetcher.fetch(template.logo_url)
            if template.logo_url
            else None
        )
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
            printed_at=datetime.now(UTC),
        )
        log.info(
            "purchase_order.pdf.render.end",
            purchase_order_id=order.id,
            bytes=len(document),
        )
        return document
