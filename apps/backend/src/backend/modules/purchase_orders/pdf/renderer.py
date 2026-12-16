"""Builds the official purchase-order PDF.

The layout reproduces the reference document
(`docs/specs/002-orden-compra/reference/planb-orden-de-compra.pdf`): title and
logo, contract/order/date band, supplier and "Facturar a" blocks, end-user
band, equipment sheet with its picture, amounts table, fixed notes, signature
block and footer.

The canvas works with top-down coordinates (like the reference PDF); the
conversion to ReportLab coordinates happens in `_Painter`.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from io import BytesIO

from reportlab.lib.colors import Color, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas as pdfcanvas

from backend.modules.purchase_orders.domain.models import PurchaseOrder
from backend.modules.purchase_orders.pdf.assets import RemoteImage
from backend.modules.purchase_orders.pdf.fonts import (
    BODY,
    BODY_BOLD,
    DISPLAY_BOLD,
    MONO,
    MONO_BOLD,
    font,
)
from backend.modules.purchase_orders.pdf.template import (
    CONFIRMATION_TEXT,
    DOCUMENT_TITLE,
    INSTRUCTION_TEXT,
    DocumentTemplate,
)

PAGE_WIDTH, PAGE_HEIGHT = A4

# Left and right edges of the content, as in the reference document.
CONTENT_LEFT = 72.2
CONTENT_RIGHT = 523.5
CONTENT_WIDTH = CONTENT_RIGHT - CONTENT_LEFT

# Header.
TITLE_TOP = 40.6
TITLE_SIZE = 31.8

# Contract / order / date band.
BAND_TOP = 91.1
BAND_HEIGHT = 26.8
BAND_TEXT_TOP = 97.5
BAND_LABEL_X = (78.6, 228.9, 379.1)

# Supplier and "Facturar a" blocks.
BLOCK_HEADER_HEIGHT = 24.1
BLOCK_ROW_PITCH = 14.3
BLOCK_SPLIT = 297.75
BLOCK_PADDING = 4.9

# End-user band.
USER_BAND_HEIGHT = 20.9
USER_LABEL_X = (76.4, 377.1)

# Equipment sheet.
EQUIPMENT_HEADING_SIZE = 15.0
EQUIPMENT_LABEL_WIDTH = 63.1
EQUIPMENT_VALUE_WIDTH = 225.2
EQUIPMENT_ROW_HEIGHT = 24.0
EQUIPMENT_TEXT_OFFSET = 7.3
EQUIPMENT_LABEL_X = 77.1
EQUIPMENT_VALUE_X = 139.9
EQUIPMENT_IMAGE_BOX = (153.7, 93.7)
EQUIPMENT_SIZES = (10.0, 9.0, 8.0)
# Bottom limit of the sheet: the importes, the notes, the signatures and the
# footer still have to fit on the same page.
EQUIPMENT_MAX_BOTTOM = 500.0

# Amounts table.
AMOUNTS_HEADER_HEIGHT = 26.9
AMOUNTS_ROW_PITCH = 25.2
AMOUNTS_HEADER_OFFSET = 6.7
AMOUNTS_COLUMN_X = (77.9, 118.5, 208.3)
AMOUNTS_SUMMARY_LABEL_X = 118.5
AMOUNTS_SUMMARY_VALUE_X = 208.3
AMOUNTS_RIGHT_LABEL_X = 318.4
AMOUNTS_PILL_X = 414.0
AMOUNTS_SEPARATOR_X = (112.5, 202.5, 312.5)

# Fixed notes.
NOTES_TITLE_SIZE = 10.0
NOTES_BULLET_X = 96.0
NOTES_BULLET_DOT_X = 84.0
NOTES_BULLET_RADIUS = 2.6
NOTES_LINE_PITCH = 14.2

# Signature block.
SIGNATURE_HEIGHT = 67.0
SIGNATURE_COLUMNS = (72.2, 222.0, 372.5, 523.5)
SIGNATURE_HEADER_OFFSET = 4.3
SIGNATURE_VALUE_OFFSET = 25.1
SIGNATURE_DATE_OFFSET = 38.6

# Footer.
FOOTER_RULE_TOP = 740.2
FOOTER_ADDRESS_SIZE = 7.3

# Gaps between blocks, as in the reference document.
GAP_BLOCK = 5.3
GAP_HEADING = 6.3
GAP_TABLE = 7.1
GAP_AMOUNTS = 5.2
GAP_NOTES = 5.4
GAP_SIGNATURES = 8.6
GAP_FOOTER = 4.6

# Colors of the design system.
BRAND_RED = Color(0.6902, 0.1216, 0.1412)
GRAY_HEADER = Color(0.851, 0.851, 0.851)
SURFACE = Color(0.9686, 0.9686, 0.9686)
RULE = Color(0.9686, 0.9686, 0.9686)
MUTED_COLOR = Color(0.3294, 0.3294, 0.3294)
PILL_SURFACE = Color(0.9059, 0.9059, 0.9059)
FOOTER_RULE_COLOR = Color(0.7059, 0.0, 0.0)


@dataclass(frozen=True, slots=True)
class LayoutBox:
    x: float
    top: float
    width: float
    height: float


LOGO_BOX = LayoutBox(x=392.0, top=30.0, width=131.5, height=56.0)


class _Painter:
    """ReportLab canvas wrapper working with top-down coordinates."""

    def __init__(self, canvas: pdfcanvas.Canvas) -> None:
        self._canvas = canvas

    def text(
        self,
        x: float,
        top: float,
        value: str,
        *,
        font_name: str = BODY,
        size: float = 10,
        align: str = "left",
        color: Color = black,
    ) -> None:
        if not value:
            return
        self._canvas.setFont(font_name, size)
        self._canvas.setFillColor(color)
        baseline = PAGE_HEIGHT - top - 0.716 * size
        if align == "right":
            self._canvas.drawRightString(x, baseline, value)
        elif align == "center":
            self._canvas.drawCentredString(x, baseline, value)
        else:
            self._canvas.drawString(x, baseline, value)

    def line(
        self,
        x1: float,
        top1: float,
        x2: float,
        top2: float,
        *,
        width: float = 0.5,
        color: Color = black,
    ) -> None:
        self._canvas.setLineWidth(width)
        self._canvas.setStrokeColor(color)
        self._canvas.line(x1, PAGE_HEIGHT - top1, x2, PAGE_HEIGHT - top2)

    def rect(
        self,
        x: float,
        top: float,
        width: float,
        height: float,
        *,
        fill: Color | None = None,
        stroke: Color | None = None,
        line_width: float = 0.5,
    ) -> None:
        self._canvas.setLineWidth(line_width)
        if fill is not None:
            self._canvas.setFillColor(fill)
        if stroke is not None:
            self._canvas.setStrokeColor(stroke)
        self._canvas.rect(
            x,
            PAGE_HEIGHT - top - height,
            width,
            height,
            stroke=1 if stroke is not None else 0,
            fill=1 if fill is not None else 0,
        )

    def round_rect(
        self,
        x: float,
        top: float,
        width: float,
        height: float,
        radius: float,
        *,
        fill: Color | None = None,
        stroke: Color | None = None,
        line_width: float = 0.5,
    ) -> None:
        self._canvas.setLineWidth(line_width)
        if fill is not None:
            self._canvas.setFillColor(fill)
        if stroke is not None:
            self._canvas.setStrokeColor(stroke)
        self._canvas.roundRect(
            x,
            PAGE_HEIGHT - top - height,
            width,
            height,
            radius,
            stroke=1 if stroke is not None else 0,
            fill=1 if fill is not None else 0,
        )

    def circle(
        self, x: float, top: float, radius: float, *, fill: Color = black
    ) -> None:
        self._canvas.setFillColor(fill)
        self._canvas.circle(x, PAGE_HEIGHT - top, radius, stroke=0, fill=1)

    def chevron(self, x: float, top: float, size: float, *, fill: Color) -> None:
        """Draws the small arrow that closes a pill."""
        path = self._canvas.beginPath()
        path.moveTo(x - size / 2, PAGE_HEIGHT - top + size / 2)
        path.lineTo(x + size / 2, PAGE_HEIGHT - top + size / 2)
        path.lineTo(x, PAGE_HEIGHT - top - size / 2)
        path.close()
        self._canvas.setFillColor(fill)
        self._canvas.drawPath(path, stroke=0, fill=1)

    def image(self, image: RemoteImage, box: LayoutBox) -> None:
        """Draws the image fitted to the box, keeping its aspect ratio."""
        if image.width <= 0 or image.height <= 0:
            return
        scale = min(box.width / image.width, box.height / image.height)
        width = image.width * scale
        height = image.height * scale
        x = box.x + (box.width - width) / 2
        top = box.top + (box.height - height) / 2
        self._canvas.drawImage(
            ImageReader(BytesIO(image.data)),
            x,
            PAGE_HEIGHT - top - height,
            width=width,
            height=height,
            mask=None,
        )


def _money(value: Decimal) -> str:
    return f"${value:,.2f}"


def _date_es(value: date) -> str:
    return value.strftime("%d/%m/%Y")


def _wrap(text: str, font_name: str, size: float, max_width: float) -> list[str]:
    """Splits the text into lines that fit the given width."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and stringWidth(candidate, font_name, size) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def _truncate(text: str, font_name: str, size: float, max_width: float) -> str:
    """Shortens the text with an ellipsis so it fits the given width."""
    if stringWidth(text, font_name, size) <= max_width:
        return text
    ellipsis = "…"
    trimmed = text
    while trimmed and stringWidth(f"{trimmed}{ellipsis}", font_name, size) > max_width:
        trimmed = trimmed[:-1]
    return f"{trimmed}{ellipsis}"


class OrderPdfRenderer:
    """Draws the purchase order on a single A4 page."""

    def render(
        self,
        order: PurchaseOrder,
        template: DocumentTemplate,
        *,
        logo: RemoteImage | None,
        product_image: RemoteImage | None,
    ) -> bytes:
        buffer = BytesIO()
        canvas = pdfcanvas.Canvas(buffer, pagesize=A4)
        painter = _Painter(canvas)

        cursor = self._draw_header(painter, order, template, logo)
        cursor = self._draw_parties(painter, order, cursor)
        cursor = self._draw_end_user(painter, order, cursor)
        cursor = self._draw_equipment(painter, order, cursor, product_image)
        cursor = self._draw_amounts(painter, order, cursor)
        cursor = self._draw_notes(painter, cursor)
        cursor = self._draw_signatures(painter, order, cursor)
        self._draw_footer(painter, template, cursor)

        canvas.showPage()
        canvas.save()
        return buffer.getvalue()

    # ---- Encabezado -------------------------------------------------------

    def _draw_header(
        self,
        painter: _Painter,
        order: PurchaseOrder,
        template: DocumentTemplate,
        logo: RemoteImage | None,
    ) -> float:
        painter.text(
            CONTENT_LEFT - 2.4,
            TITLE_TOP,
            DOCUMENT_TITLE,
            font_name=font(DISPLAY_BOLD),
            size=TITLE_SIZE,
            color=MUTED_COLOR,
        )
        if logo is not None:
            painter.image(logo, LOGO_BOX)

        painter.rect(
            CONTENT_LEFT,
            BAND_TOP,
            CONTENT_WIDTH,
            BAND_HEIGHT,
            fill=SURFACE,
            stroke=RULE,
            line_width=0.75,
        )
        self._label_value(
            painter,
            BAND_LABEL_X[0],
            BAND_TEXT_TOP,
            "Contrato:",
            order.contract_number or "",
            value_font=font(MONO),
        )
        self._label_value(
            painter,
            BAND_LABEL_X[1],
            BAND_TEXT_TOP,
            "No. Orden:",
            order.order_number,
        )
        painter.text(
            BAND_LABEL_X[2],
            BAND_TEXT_TOP,
            "Fecha:",
            font_name=font(BODY_BOLD),
            size=10,
        )
        self._pill(
            painter,
            BAND_LABEL_X[2]
            + stringWidth("Fecha:", font(BODY_BOLD), 10)
            + stringWidth(" ", font(BODY_BOLD), 10),
            BAND_TEXT_TOP,
            _date_es(order.issued_on),
            fill=PILL_SURFACE,
            text_color=black,
            font_name=font(MONO),
            size=9,
        )
        return BAND_TOP + BAND_HEIGHT

    # ---- Proveedor y "Facturar a" -----------------------------------------

    def _draw_parties(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        supplier = order.supplier
        entity = order.billing_entity
        top += GAP_BLOCK

        painter.rect(
            CONTENT_LEFT,
            top,
            BLOCK_SPLIT - CONTENT_LEFT,
            BLOCK_HEADER_HEIGHT,
            fill=GRAY_HEADER,
            stroke=RULE,
            line_width=0.75,
        )
        painter.rect(
            BLOCK_SPLIT,
            top,
            CONTENT_RIGHT - BLOCK_SPLIT,
            BLOCK_HEADER_HEIGHT,
            fill=BRAND_RED,
            stroke=BRAND_RED,
        )
        painter.text(
            CONTENT_LEFT + BLOCK_PADDING,
            top + 5.2,
            "Proveedor:",
            font_name=font(BODY_BOLD),
            size=10,
        )
        painter.text(
            BLOCK_SPLIT + BLOCK_PADDING,
            top + 5.2,
            "Facturar a:",
            font_name=font(BODY_BOLD),
            size=10,
            color=white,
        )

        left_rows = [
            ("Empresa:", supplier.legal_name),
            ("RFC:", supplier.tax_id),
            ("Dirección:", ", ".join(supplier.address_lines)),
            ("Asesor:", supplier.advisor.name if supplier.advisor else ""),
            ("Correo:", (supplier.advisor.email or "") if supplier.advisor else ""),
        ]
        right_rows = [
            ("Empresa:", entity.legal_name),
            ("RFC:", entity.tax_id),
            ("Dirección:", ", ".join(entity.address_lines)),
            (
                "Régimen fiscal:",
                f"{entity.tax_regime.code} {entity.tax_regime.name}",
            ),
        ]

        rows_top = top + BLOCK_HEADER_HEIGHT + 4.3
        left_width = BLOCK_SPLIT - CONTENT_LEFT - BLOCK_PADDING - 4
        right_width = CONTENT_RIGHT - BLOCK_SPLIT - BLOCK_PADDING - 4
        left_layout = self._layout_rows(left_rows, left_width)
        right_layout = self._layout_rows(right_rows, right_width)
        heights = []
        line_counts = []
        for index in range(max(len(left_layout), len(right_layout))):
            left_lines = len(left_layout[index][2]) if index < len(left_layout) else 1
            right_lines = (
                len(right_layout[index][2]) if index < len(right_layout) else 1
            )
            lines = max(left_lines, right_lines, 1)
            line_counts.append(lines)
            heights.append(lines * BLOCK_ROW_PITCH)
        self._draw_rows(
            painter,
            CONTENT_LEFT + BLOCK_PADDING,
            rows_top,
            left_layout,
            heights,
        )
        self._draw_rows(
            painter,
            BLOCK_SPLIT + BLOCK_PADDING,
            rows_top,
            right_layout,
            heights,
        )
        bottom = rows_top + sum(heights[:-1]) + line_counts[-1] * BLOCK_ROW_PITCH + 3.7
        painter.rect(
            CONTENT_LEFT,
            top,
            CONTENT_WIDTH,
            bottom - top,
            fill=None,
            stroke=RULE,
            line_width=0.75,
        )
        return bottom

    def _layout_rows(
        self, rows: list[tuple[str, str]], width: float
    ) -> list[tuple[str, str, list[str]]]:
        """Splits the value of every row into the lines that fit the column."""
        label_font = font(BODY_BOLD)
        gap = stringWidth(" ", label_font, 10)
        layout: list[tuple[str, str, list[str]]] = []
        for label, value in rows:
            if not value:
                layout.append((label, value, []))
                continue
            data_font = font(MONO) if label == "RFC:" else font(BODY)
            available = width - stringWidth(label, label_font, 10) - gap
            layout.append((label, value, _wrap(value, data_font, 10, available)))
        return layout

    def _draw_rows(
        self,
        painter: _Painter,
        x: float,
        top: float,
        rows: list[tuple[str, str, list[str]]],
        heights: list[float],
    ) -> None:
        """Draws the label/value rows of a column with the shared row heights."""
        label_font = font(BODY_BOLD)
        value_font = font(BODY)
        gap = stringWidth(" ", label_font, 10)
        cursor = top
        for index, (label, value, lines) in enumerate(rows):
            painter.text(x, cursor, label, font_name=label_font, size=10, color=black)
            if value:
                data_font = font(MONO) if label == "RFC:" else value_font
                value_x = x + stringWidth(label, label_font, 10) + gap
                for offset, line in enumerate(lines):
                    painter.text(
                        value_x,
                        cursor + offset * BLOCK_ROW_PITCH,
                        line,
                        font_name=data_font,
                        size=10,
                    )
            cursor += heights[index]

    # ---- Banda del cliente final ------------------------------------------

    def _draw_end_user(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        band_top = top + GAP_BLOCK
        painter.rect(
            CONTENT_LEFT,
            band_top,
            CONTENT_WIDTH,
            USER_BAND_HEIGHT,
            fill=SURFACE,
            stroke=RULE,
            line_width=0.75,
        )
        end_user = order.end_user
        self._label_value(
            painter,
            USER_LABEL_X[0],
            band_top + 5.0,
            "Usuario Final:",
            f"({end_user.person_type.value}) {end_user.full_name}",
            size=9,
        )
        self._label_value(
            painter,
            USER_LABEL_X[1],
            band_top + 5.0,
            "RFC:",
            end_user.tax_id,
            size=9,
            value_font=font(MONO),
        )
        return band_top + USER_BAND_HEIGHT

    # ---- Ficha del equipo --------------------------------------------------

    def _draw_equipment(
        self,
        painter: _Painter,
        order: PurchaseOrder,
        top: float,
        product_image: RemoteImage | None,
    ) -> float:
        painter.text(
            CONTENT_LEFT - 0.2,
            top + GAP_HEADING,
            "Detalles del Equipo:",
            font_name=font(DISPLAY_BOLD),
            size=EQUIPMENT_HEADING_SIZE,
        )
        table_top = top + GAP_HEADING + EQUIPMENT_HEADING_SIZE + GAP_TABLE
        item = order.items[0]
        rows = [
            ("Marca:", item.brand),
            ("Modelo:", item.model),
            ("Año:", str(item.model_year)),
            ("Color:", item.color),
            ("Versión:", item.version),
            ("No. Serie:", item.serial_number),
            ("Equipo:", item.equipment),
        ]

        label_font = font(BODY_BOLD)
        value_width = EQUIPMENT_VALUE_WIDTH - (EQUIPMENT_VALUE_X - 135.3) - 6
        size, wrapped, pitch = self._fit_equipment(
            rows, value_width, EQUIPMENT_MAX_BOTTOM - table_top
        )
        value_font = font(BODY)
        cursor = table_top
        for (label, _value), lines in zip(rows, wrapped, strict=True):
            row_height = max(EQUIPMENT_ROW_HEIGHT, len(lines) * pitch + 9)
            painter.rect(
                CONTENT_LEFT,
                cursor,
                EQUIPMENT_LABEL_WIDTH,
                row_height,
                fill=BRAND_RED,
                stroke=RULE,
                line_width=0.75,
            )
            painter.rect(
                CONTENT_LEFT + EQUIPMENT_LABEL_WIDTH,
                cursor,
                EQUIPMENT_VALUE_WIDTH,
                row_height,
                fill=white,
                stroke=RULE,
                line_width=0.75,
            )
            painter.text(
                EQUIPMENT_LABEL_X,
                cursor + EQUIPMENT_TEXT_OFFSET,
                label,
                font_name=label_font,
                size=10,
                color=white,
            )
            data_font = font(MONO) if label == "No. Serie:" else value_font
            for offset, line in enumerate(lines):
                painter.text(
                    EQUIPMENT_VALUE_X,
                    cursor + EQUIPMENT_TEXT_OFFSET + offset * pitch,
                    line,
                    font_name=data_font,
                    size=size,
                    color=black,
                )
            cursor += row_height

        table_bottom = cursor
        painter.line(
            CONTENT_LEFT + EQUIPMENT_LABEL_WIDTH + EQUIPMENT_VALUE_WIDTH,
            table_top,
            CONTENT_LEFT + EQUIPMENT_LABEL_WIDTH + EQUIPMENT_VALUE_WIDTH,
            table_bottom,
            width=0.75,
            color=RULE,
        )
        painter.rect(
            CONTENT_LEFT,
            table_top,
            CONTENT_WIDTH,
            table_bottom - table_top,
            fill=None,
            stroke=RULE,
            line_width=0.75,
        )
        if product_image is not None:
            image_height = EQUIPMENT_IMAGE_BOX[1]
            painter.image(
                product_image,
                LayoutBox(
                    x=364.5,
                    top=table_top + (table_bottom - table_top - image_height) / 2,
                    width=EQUIPMENT_IMAGE_BOX[0],
                    height=image_height,
                ),
            )
        return table_bottom

    # ---- Importes ----------------------------------------------------------

    def _draw_amounts(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        table_top = top + GAP_AMOUNTS
        item = order.items[0]
        item_top = table_top + AMOUNTS_HEADER_HEIGHT + 5.1
        summary_top = item_top + AMOUNTS_ROW_PITCH
        table_bottom = summary_top + 2 * AMOUNTS_ROW_PITCH + 16.0

        painter.rect(
            CONTENT_LEFT,
            table_top,
            CONTENT_WIDTH,
            AMOUNTS_HEADER_HEIGHT,
            fill=SURFACE,
            stroke=RULE,
            line_width=0.75,
        )
        # The band of the payment terms is painted before its content so the
        # labels and the pills stay on top of it.
        painter.rect(
            AMOUNTS_SEPARATOR_X[2],
            table_top + AMOUNTS_HEADER_HEIGHT,
            CONTENT_RIGHT - AMOUNTS_SEPARATOR_X[2],
            table_bottom - table_top - AMOUNTS_HEADER_HEIGHT,
            fill=SURFACE,
        )
        header_top = table_top + AMOUNTS_HEADER_OFFSET
        painter.text(
            AMOUNTS_COLUMN_X[0], header_top, "Cant.", font_name=font(BODY_BOLD), size=10
        )
        painter.text(
            AMOUNTS_COLUMN_X[1],
            header_top,
            "Precio Unit",
            font_name=font(BODY_BOLD),
            size=10,
        )
        painter.text(
            AMOUNTS_COLUMN_X[2],
            header_top,
            "Total",
            font_name=font(BODY_BOLD),
            size=10,
        )
        painter.text(
            AMOUNTS_RIGHT_LABEL_X,
            header_top,
            "Fecha de Pago:",
            font_name=font(BODY_BOLD),
            size=10,
        )
        self._pill(
            painter,
            AMOUNTS_PILL_X,
            header_top,
            _date_es(order.scheduled_payment_date),
            fill=PILL_SURFACE,
            text_color=black,
            font_name=font(MONO),
            size=9,
        )

        item_top = table_top + AMOUNTS_HEADER_HEIGHT + 5.1
        painter.text(
            AMOUNTS_COLUMN_X[0],
            item_top,
            str(item.quantity),
            font_name=font(BODY),
            size=10,
        )
        painter.text(
            AMOUNTS_COLUMN_X[1],
            item_top,
            _money(item.unit_price),
            font_name=font(MONO),
            size=10,
        )
        painter.text(
            AMOUNTS_COLUMN_X[2],
            item_top,
            _money(item.line_total),
            font_name=font(MONO),
            size=10,
        )

        totals = [
            ("Subtotal:", _money(order.subtotal)),
            ("Descuento:", _money(order.discount)),
            ("Total:", _money(order.total)),
        ]
        for index, (label, value) in enumerate(totals):
            row_top = summary_top + index * AMOUNTS_ROW_PITCH
            painter.text(
                AMOUNTS_SUMMARY_LABEL_X,
                row_top,
                label,
                font_name=font(BODY_BOLD),
                size=10,
            )
            painter.text(
                AMOUNTS_SUMMARY_VALUE_X,
                row_top,
                value,
                font_name=font(MONO),
                size=10,
            )

        terms = [
            ("Método de pago:", order.payment_method.code, ""),
            (
                "Uso de CFDI:",
                order.cfdi_usage.code,
                f" {order.cfdi_usage.name}",
            ),
            ("Forma de Pago:", order.payment_term.code, ""),
        ]
        for index, (label, code, name) in enumerate(terms):
            row_top = item_top + index * AMOUNTS_ROW_PITCH
            painter.text(
                AMOUNTS_RIGHT_LABEL_X,
                row_top,
                label,
                font_name=font(BODY_BOLD),
                size=10,
            )
            value_x = (
                AMOUNTS_RIGHT_LABEL_X
                + stringWidth(label, font(BODY_BOLD), 10)
                + stringWidth(" ", font(BODY_BOLD), 10)
            )
            painter.text(
                value_x,
                row_top,
                code,
                font_name=font(MONO_BOLD),
                size=10,
                color=black,
            )
            if name:
                painter.text(
                    value_x + stringWidth(code, font(MONO_BOLD), 10),
                    row_top,
                    _truncate(
                        name,
                        font(BODY),
                        10,
                        CONTENT_RIGHT - value_x - 4,
                    ),
                    font_name=font(BODY),
                    size=10,
                    color=black,
                )

        table_bottom = summary_top + 2 * AMOUNTS_ROW_PITCH + 16.0
        for separator_x in AMOUNTS_SEPARATOR_X:
            painter.line(
                separator_x,
                table_top,
                separator_x,
                table_bottom,
                width=0.5,
                color=RULE,
            )
        for index in range(3):
            separator_top = item_top + 20.3 + index * AMOUNTS_ROW_PITCH
            painter.line(
                AMOUNTS_SEPARATOR_X[2],
                separator_top,
                CONTENT_RIGHT,
                separator_top,
                width=0.75,
                color=white,
            )
        painter.rect(
            CONTENT_LEFT,
            table_top,
            CONTENT_WIDTH,
            table_bottom - table_top,
            fill=None,
            stroke=RULE,
            line_width=0.75,
        )
        return table_bottom

    # ---- Notas fijas -------------------------------------------------------

    def _draw_notes(self, painter: _Painter, top: float) -> float:
        title_top = top + GAP_NOTES
        painter.text(
            CONTENT_LEFT - 0.2,
            title_top,
            "Importante:",
            font_name=font(BODY_BOLD),
            size=NOTES_TITLE_SIZE,
        )
        cursor = title_top + 19.4
        for text, size, bold in (
            (CONFIRMATION_TEXT, 10.0, False),
            (INSTRUCTION_TEXT, 9.0, True),
        ):
            lines = _wrap(
                text, font(BODY_BOLD if bold else BODY), size, CONTENT_WIDTH - 27
            )
            for index, line in enumerate(lines):
                if index == 0:
                    painter.circle(
                        NOTES_BULLET_DOT_X,
                        cursor + 5.3,
                        NOTES_BULLET_RADIUS,
                        fill=black,
                    )
                painter.text(
                    NOTES_BULLET_X,
                    cursor,
                    line,
                    font_name=font(BODY_BOLD if bold else BODY),
                    size=size,
                    color=black,
                )
                cursor += NOTES_LINE_PITCH
            cursor += 1.1
        return cursor

    # ---- Firmas ------------------------------------------------------------

    def _draw_signatures(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        block_top = top + GAP_SIGNATURES
        painter.rect(
            CONTENT_LEFT,
            block_top,
            CONTENT_WIDTH,
            SIGNATURE_HEIGHT,
            fill=None,
            stroke=RULE,
            line_width=0.75,
        )
        headers = ("Solicitado por:", "Aprobado por:", "Firma de Autorización:")
        for index, header in enumerate(headers):
            painter.text(
                SIGNATURE_COLUMNS[index] + 4.2,
                block_top + SIGNATURE_HEADER_OFFSET,
                header,
                font_name=font(BODY_BOLD),
                size=10,
            )
        for separator_x in SIGNATURE_COLUMNS[1:3]:
            painter.line(
                separator_x,
                block_top,
                separator_x,
                block_top + SIGNATURE_HEIGHT,
                width=0.5,
                color=RULE,
            )
        painter.line(
            CONTENT_LEFT,
            block_top + SIGNATURE_HEADER_OFFSET + 12.0,
            CONTENT_RIGHT,
            block_top + SIGNATURE_HEADER_OFFSET + 12.0,
            width=0.5,
            color=RULE,
        )

        requested_x = SIGNATURE_COLUMNS[0] + 4.2
        approved_x = SIGNATURE_COLUMNS[1] + 4.2
        self._label_value(
            painter,
            requested_x,
            block_top + SIGNATURE_VALUE_OFFSET,
            "Ejecutivo:",
            order.requested_by_name,
            size=10,
        )
        painter.text(
            requested_x,
            block_top + SIGNATURE_DATE_OFFSET,
            "Fecha:",
            font_name=font(BODY_BOLD),
            size=10,
        )
        painter.text(
            requested_x
            + stringWidth("Fecha:", font(BODY_BOLD), 10)
            + stringWidth(" ", font(BODY_BOLD), 10),
            block_top + SIGNATURE_DATE_OFFSET,
            _date_es(order.issued_on),
            font_name=font(MONO),
            size=10,
        )
        painter.text(
            approved_x,
            block_top + SIGNATURE_VALUE_OFFSET,
            "Director:",
            font_name=font(BODY_BOLD),
            size=10,
        )
        painter.text(
            approved_x,
            block_top + SIGNATURE_DATE_OFFSET,
            "Fecha:",
            font_name=font(BODY_BOLD),
            size=10,
        )
        return block_top + SIGNATURE_HEIGHT

    # ---- Pie ---------------------------------------------------------------

    def _draw_footer(
        self, painter: _Painter, template: DocumentTemplate, top: float
    ) -> None:
        rule_top = max(top + GAP_FOOTER, FOOTER_RULE_TOP)
        painter.line(
            CONTENT_LEFT + 1.5,
            rule_top,
            CONTENT_RIGHT - 1.7,
            rule_top,
            width=0.9,
            color=FOOTER_RULE_COLOR,
        )
        painter.text(
            PAGE_WIDTH / 2,
            rule_top + 4.4,
            template.address,
            font_name=font(DISPLAY_BOLD),
            size=FOOTER_ADDRESS_SIZE,
            align="center",
            color=MUTED_COLOR,
        )

    # ---- Helpers -----------------------------------------------------------

    def _fit_equipment(
        self, rows: list[tuple[str, str]], value_width: float, available: float
    ) -> tuple[float, list[list[str]], float]:
        """Fits the equipment sheet on the page.

        The values are written with the size of the reference document while
        they fit; when a value is too long the size is reduced and, as a last
        measure, the text is shortened so the document always keeps its single
        page with the signature block and the footer.
        """
        for size in EQUIPMENT_SIZES:
            pitch = size + 1.5
            wrapped = [
                _wrap(value, font(BODY), size, value_width) or [""] for _, value in rows
            ]
            height = sum(
                max(EQUIPMENT_ROW_HEIGHT, len(lines) * pitch + 9) for lines in wrapped
            )
            if height <= available:
                return size, wrapped, pitch

        size = EQUIPMENT_SIZES[-1]
        pitch = size + 1.5
        wrapped = [
            _wrap(value, font(BODY), size, value_width) or [""] for _, value in rows
        ]
        extra_lines = int(max(0, available - len(rows) * EQUIPMENT_ROW_HEIGHT) // pitch)
        shortened: list[list[str]] = []
        for lines in wrapped:
            keep = max(1, min(len(lines), 1 + extra_lines))
            kept = lines[:keep]
            if keep < len(lines):
                kept[-1] = _truncate(f"{kept[-1]}…", font(BODY), size, value_width)
            extra_lines -= keep - 1
            shortened.append(kept)
        return size, shortened, pitch

    def _label_value(
        self,
        painter: _Painter,
        x: float,
        top: float,
        label: str,
        value: str,
        *,
        size: float = 10,
        value_font: str | None = None,
    ) -> None:
        label_font = font(BODY_BOLD)
        painter.text(x, top, label, font_name=label_font, size=size, color=black)
        if value:
            gap = stringWidth(" ", label_font, size)
            painter.text(
                x + stringWidth(label, label_font, size) + gap,
                top,
                value,
                font_name=value_font or font(BODY),
                size=size,
                color=black,
            )

    def _pill(
        self,
        painter: _Painter,
        x: float,
        top: float,
        value: str,
        *,
        fill: Color,
        text_color: Color,
        font_name: str,
        size: float,
        max_width: float | None = None,
    ) -> None:
        """Draws a rounded pill with its value, as in the reference document."""
        if not value:
            return
        available = max_width or (CONTENT_RIGHT - x - 6)
        text = _truncate(value, font_name, size, available - 14)
        text_width = stringWidth(text, font_name, size)
        height = size + 2.6
        width = text_width + 13
        painter.round_rect(
            x,
            top - 1.3,
            width,
            height,
            height / 2,
            fill=fill,
        )
        painter.text(
            x + 5,
            top + 0.4,
            text,
            font_name=font_name,
            size=size,
            color=text_color,
        )
        painter.chevron(x + width - 6.0, top + 1.6, 3.4, fill=text_color)
