"""Images stamped on the PDF: the company logo and the equipment picture."""

import io
from importlib.resources import files

import httpx
from PIL import Image, UnidentifiedImageError

from backend.core.logging import log

# Images come from a web link: the size is capped so huge files are not
# dragged into the PDF generation.
MAX_IMAGE_BYTES = 8 * 1024 * 1024
DOWNLOAD_TIMEOUT_SECONDS = 15.0

# The logo travels with the application: the document always carries the brand,
# even when no web link is configured or the link cannot be reached.
LOGO_PACKAGE = "backend.modules.purchase_orders.pdf"
LOGO_FILENAME = "planb-logo.png"


class RemoteImage:
    """Imagen descargada, ya normalizada a PNG."""

    def __init__(self, data: bytes, width: int, height: int) -> None:
        self.data = data
        self.width = width
        self.height = height


class RemoteImageFetcher:
    """External adapter: downloads images from their web links."""

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client
        self._owned_client = client is None

    async def fetch(self, url: str) -> RemoteImage | None:
        """Downloads the image; returns None when it cannot be fetched."""
        if not url:
            return None
        client = self._client or httpx.AsyncClient(timeout=DOWNLOAD_TIMEOUT_SECONDS)
        try:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()
            content = response.content
        except httpx.HTTPError as exc:
            log.warning(
                "purchase_order.pdf.image_download_failed", url=url, reason=str(exc)
            )
            return None
        finally:
            if self._owned_client and self._client is None:
                await client.aclose()

        if len(content) > MAX_IMAGE_BYTES:
            log.warning("purchase_order.pdf.image_too_large", url=url)
            return None

        return _to_image(content, url=url)


def load_bundled_logo() -> RemoteImage | None:
    """Reads the logo that travels with the application."""
    try:
        content = files(LOGO_PACKAGE).joinpath(LOGO_FILENAME).read_bytes()
    except (FileNotFoundError, OSError) as exc:
        log.warning("purchase_order.pdf.logo_missing", reason=str(exc))
        return None
    return _to_image(content, url=LOGO_FILENAME)


def _to_image(content: bytes, *, url: str) -> RemoteImage | None:
    """Normalizes the image to PNG, the format the PDF renderer draws."""
    try:
        with Image.open(io.BytesIO(content)) as image:
            normalized = image.convert("RGB")
            buffer = io.BytesIO()
            normalized.save(buffer, format="PNG")
            return RemoteImage(
                data=buffer.getvalue(),
                width=normalized.width,
                height=normalized.height,
            )
    except (UnidentifiedImageError, OSError) as exc:
        log.warning("purchase_order.pdf.image_not_decodable", url=url, reason=str(exc))
        return None
