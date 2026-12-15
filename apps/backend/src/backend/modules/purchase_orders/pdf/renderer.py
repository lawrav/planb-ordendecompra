"""Builds the official purchase-order PDF.

The layout reproduces the lessor's reference document
(`docs/specs/002-orden-compra/reference/26009-orden-de-compra.pdf`): header with
the logo and the company data, supplier block, "Facturar a" block, standard
confirmation text, end user, equipment sheet with its image, amounts table,
note, signature space and footer.

The canvas works with top-down coordinates (like the reference PDF); the
conversion to ReportLab coordinates happens in `_Painter`.
"""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO

from reportlab.lib.colors import Color, black, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas as pdfcanvas

from backend.modules.purchase_orders.domain.models import PurchaseOrder
from backend.modules.purchase_orders.pdf.assets import RemoteImage
from backend.modules.purchase_orders.pdf.template import (
    CONFIRMATION_TEXT,
    DOCUMENT_TITLE,
    NOTE_TEXT,
    SIGNATURE_LABEL,
    DocumentTemplate,
)

PAGE_WIDTH, PAGE_HEIGHT = letter

MARGIN_LEFT = 20.0
MARGIN_RIGHT = 592.0

# Available width for the left column values (supplier).
SUPPLIER_VALUE_WIDTH = 213.0

# Available width for the payment terms and CFDI usage block.
PAYMENT_TERMS_WIDTH = 242.0

FONT_REGULAR = "Helvetica"
FONT_BOLD = "Helvetica-Bold"
FONT_SERIF_BOLD = "Times-Bold"

# Cap height above the baseline, as a fraction of the font size.
CAP_HEIGHT = 0.716

BOX_FILL = Color(0.92, 0.92, 0.92)
BOX_BORDER = Color(0.6, 0.6, 0.6)
FOOTER_RULE_COLOR = Color(0.404, 0.114, 0.0)
MUTED_COLOR = Color(0.2, 0.2, 0.2)


@dataclass(frozen=True, slots=True)
class LayoutBox:
    x: float
    top: float
    width: float
    height: float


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
        font: str = FONT_REGULAR,
        size: float = 10,
        align: str = "left",
        color: Color = black,
    ) -> None:
        if not value:
            return
        self._canvas.setFont(font, size)
        self._canvas.setFillColor(color)
        baseline = PAGE_HEIGHT - top - CAP_HEIGHT * size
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


def _printed_at(value: datetime) -> str:
    meridiem = "a.m." if value.hour < 12 else "p.m."
    return f"{value.strftime('%d/%m/%y, %-I:%M:%S')} {meridiem}"


def _wrap(text: str, font: str, size: float, max_width: float) -> list[str]:
    """Splits the text into lines that fit the given width."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and stringWidth(candidate, font, size) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


class OrderPdfRenderer:
    """Draws the purchase order on a single letter-size PDF page."""

    def render(
        self,
        order: PurchaseOrder,
        template: DocumentTemplate,
        *,
        logo: RemoteImage | None,
        product_image: RemoteImage | None,
        printed_at: datetime,
    ) -> bytes:
        buffer = BytesIO()
        canvas = pdfcanvas.Canvas(buffer, pagesize=letter)
        painter = _Painter(canvas)

        self._draw_header(painter, order, template, logo)
        left_bottom = self._draw_supplier(painter, order)
        right_bottom = self._draw_billing_entity(painter, order)
        right_bottom = self._draw_payment_terms(painter, order, right_bottom)

        cursor = max(left_bottom, right_bottom) + 14
        cursor = self._draw_confirmation(painter, cursor)
        cursor = self._draw_scheduled_payment(painter, order, cursor)
        cursor = self._draw_end_user(painter, order, cursor)
        equipment_bottom = self._draw_equipment(painter, order, cursor)
        self._draw_amounts(painter, order, product_image)
        self._draw_closing(painter, order, equipment_bottom)
        self._draw_footer(painter, template, printed_at)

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
    ) -> None:
        if logo is not None:
            painter.image(logo, LayoutBox(x=20, top=23, width=175, height=46))
        painter.text(20, 76, template.company_name, font=FONT_BOLD, size=11)
        painter.text(
            PAGE_WIDTH / 2,
            74,
            DOCUMENT_TITLE,
            font=FONT_BOLD,
            size=18,
            align="center",
        )
        self._draw_label_value(painter, 489, 70, "Fecha :", _date_es(order.issued_on))
        self._draw_label_value(painter, 487, 94, "Nº :", order.order_number)

    def _draw_label_value(
        self, painter: _Painter, label_right: float, top: float, label: str, value: str
    ) -> None:
        painter.text(label_right, top, label, font=FONT_BOLD, size=10, align="right")
        painter.text(label_right + 6, top, value, font=FONT_REGULAR, size=10)

    # ---- Supplier block --------------------------------------------------

    def _draw_supplier(self, painter: _Painter, order: PurchaseOrder) -> float:
        supplier = order.supplier
        painter.text(21, 107, "Proveedor :", font=FONT_BOLD, size=10)
        for offset, line in enumerate(
            _wrap(supplier.legal_name, FONT_REGULAR, 10, SUPPLIER_VALUE_WIDTH) or [""]
        ):
            painter.text(87, 107 + offset * 12, line, font=FONT_REGULAR, size=10)

        cursor = 137.0
        self._draw_row(painter, cursor, "R.F.C.", supplier.tax_id)
        cursor += 17
        self._draw_row(painter, cursor, "Dirección:", "")
        cursor += 15
        for line in supplier.address_lines:
            for offset, part in enumerate(
                _wrap(line, FONT_REGULAR, 11, SUPPLIER_VALUE_WIDTH) or [""]
            ):
                painter.text(87, cursor + offset * 12, part, font=FONT_REGULAR, size=11)
            cursor += 12 * max(
                1, len(_wrap(line, FONT_REGULAR, 11, SUPPLIER_VALUE_WIDTH) or [""])
            )
        if supplier.phone:
            painter.text(89, cursor, supplier.phone, font=FONT_REGULAR, size=11)
            cursor += 17
        if supplier.advisor:
            self._draw_row(painter, cursor, "Asesor:", supplier.advisor.name)
            cursor += 17
            self._draw_row(painter, cursor, "email:", supplier.advisor.email or "")
            cursor += 16
        if supplier.contract_number:
            self._draw_row(painter, cursor, "Contrato:", supplier.contract_number)
            cursor += 19
        if supplier.executive:
            self._draw_row(painter, cursor, "Ejecutivo:", supplier.executive.name)
            cursor += 12
        return cursor

    def _draw_row(
        self, painter: _Painter, top: float, label: str, value: str, size: float = 11
    ) -> None:
        painter.text(81, top, label, font=FONT_BOLD, size=size, align="right")
        if value:
            painter.text(87, top, value, font=FONT_REGULAR, size=size)

    # ---- Bloque "Facturar a" ---------------------------------------------

    def _draw_billing_entity(self, painter: _Painter, order: PurchaseOrder) -> float:
        entity = order.billing_entity
        box_left = 310.0
        box_right = MARGIN_RIGHT
        label_right = 369.0
        value_left = 376.0
        value_width = box_right - value_left - 8

        rows: list[tuple[str, str]] = [
            ("Facturar a :", entity.legal_name),
            ("R.F.C.:", entity.tax_id),
            (
                "Régimen fiscal:",
                f"{entity.tax_regime.code} {entity.tax_regime.name}",
            ),
        ]
        for index, line in enumerate(entity.address_lines):
            # The "Dirección:" label only shows on the first line.
            rows.append(("Dirección:" if index == 0 else "", line))
        if entity.email:
            rows.append(("email:", entity.email))

        # Every row is drawn at its own position; a value that does not fit on a
        # single line is split and the row grows.
        laid_out: list[tuple[str, str, float, list[str]]] = []
        row_top = 116.0
        for label, value in rows:
            lines = _wrap(value, FONT_REGULAR, 11, value_width) or [""]
            laid_out.append((label, value, row_top, lines))
            row_top += 12 * len(lines)

        box_top = 112.0
        box_bottom = row_top + 4
        painter.rect(
            box_left,
            box_top,
            box_right - box_left,
            box_bottom - box_top,
            fill=BOX_FILL,
            stroke=BOX_BORDER,
            line_width=0.5,
        )
        painter.rect(
            box_left,
            box_top,
            61,
            box_bottom - box_top,
            fill=BOX_FILL,
            stroke=BOX_BORDER,
            line_width=0.5,
        )

        for label, _value, position, lines in laid_out:
            if label:
                painter.text(
                    label_right, position, label, font=FONT_BOLD, size=10, align="right"
                )
            for offset, line in enumerate(lines):
                painter.text(
                    value_left,
                    position + offset * 12,
                    line,
                    font=FONT_REGULAR,
                    size=11,
                )

        return box_bottom

    # ---- Payment method, payment term and CFDI usage ------------------------

    def _draw_payment_terms(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        cursor = top + 6
        method_line = (
            f"Método de pago: {order.payment_method.code}"
            f"   Forma de pago: {order.payment_term.code}"
        )
        usage_line = f"Uso de CFDI: {order.cfdi_usage.code} {order.cfdi_usage.name}"
        for line in _wrap(method_line, FONT_SERIF_BOLD, 13, PAYMENT_TERMS_WIDTH):
            painter.text(350, cursor, line, font=FONT_SERIF_BOLD, size=13)
            cursor += 15
        for line in _wrap(usage_line, FONT_SERIF_BOLD, 13, PAYMENT_TERMS_WIDTH):
            painter.text(350, cursor, line, font=FONT_SERIF_BOLD, size=13)
            cursor += 15
        return cursor

    # ---- Standard text and end user ---------------------------------------

    def _draw_confirmation(self, painter: _Painter, top: float) -> float:
        cursor = top
        for line in _wrap(CONFIRMATION_TEXT, FONT_REGULAR, 12, 560):
            painter.text(29, cursor, line, font=FONT_REGULAR, size=12)
            cursor += 14
        return cursor + 4

    def _draw_scheduled_payment(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        painter.text(
            473,
            top,
            "Fecha programada de Pago :",
            font=FONT_BOLD,
            size=10,
            align="right",
        )
        painter.text(
            482, top, _date_es(order.scheduled_payment_date), font=FONT_REGULAR, size=10
        )
        return top + 18

    def _draw_end_user(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        end_user = order.end_user
        cursor = top + 12
        painter.text(
            113, cursor, "Usuario Final:", font=FONT_BOLD, size=11, align="right"
        )
        painter.text(
            121,
            cursor,
            f"({end_user.person_type.value}) {end_user.full_name}",
            font=FONT_REGULAR,
            size=11,
        )
        cursor += 15
        painter.text(109, cursor, "RFC :", font=FONT_BOLD, size=10, align="right")
        painter.text(121, cursor, end_user.tax_id, font=FONT_REGULAR, size=12)
        if end_user.contract_number:
            cursor += 15
            painter.text(
                109, cursor, "Contrato :", font=FONT_BOLD, size=10, align="right"
            )
            painter.text(
                121, cursor, end_user.contract_number, font=FONT_REGULAR, size=12
            )
        return cursor + 20

    # ---- Equipment sheet ---------------------------------------------------

    def _draw_equipment(
        self, painter: _Painter, order: PurchaseOrder, top: float
    ) -> float:
        item = order.items[0]
        rows = [
            ("Marca:", item.brand),
            ("Unidad:", item.model),
            ("Versión:", item.version),
            ("Año Modelo:", str(item.model_year)),
            ("Color:", item.color),
            ("No Serie:", item.serial_number),
            ("Equipo:", item.equipment),
        ]
        cursor = top
        for label, value in rows:
            painter.text(99, cursor, label, font=FONT_BOLD, size=11, align="right")
            painter.text(105, cursor, value, font=FONT_REGULAR, size=11)
            cursor += 17
        return cursor

    # ---- Importes ---------------------------------------------------------

    def _draw_amounts(
        self,
        painter: _Painter,
        order: PurchaseOrder,
        product_image: RemoteImage | None,
    ) -> None:
        item = order.items[0]
        if product_image is not None:
            painter.image(
                product_image, LayoutBox(x=382, top=373, width=174, height=97)
            )

        columns = (365.0, 419.5, 494.5, 570.5)
        header_top = 474.5
        header_height = 24.0
        row_height = 28.0

        self._draw_table_cell(
            painter, columns[0], columns[1], header_top, header_height, "Cantidad", True
        )
        self._draw_table_cell(
            painter,
            columns[1],
            columns[2],
            header_top,
            header_height,
            "Precio/Uni.",
            True,
        )
        self._draw_table_cell(
            painter, columns[2], columns[3], header_top, header_height, "Total", True
        )
        self._draw_table_cell(
            painter,
            columns[0],
            columns[1],
            header_top + header_height,
            row_height,
            str(item.quantity),
            False,
        )
        self._draw_table_cell(
            painter,
            columns[1],
            columns[2],
            header_top + header_height,
            row_height,
            _money(item.unit_price),
            False,
        )
        self._draw_table_cell(
            painter,
            columns[2],
            columns[3],
            header_top + header_height,
            row_height,
            _money(item.line_total),
            False,
        )

        cursor = header_top + header_height + row_height + 3
        self._draw_total_row(painter, "Subtotal", _money(order.subtotal), cursor)
        cursor += 17
        self._draw_total_row(painter, "Descuento", _money(order.discount), cursor)
        cursor += 17
        self._draw_total_row(painter, "IVA (16%)", _money(order.tax_amount), cursor)
        cursor += 18
        painter.text(491, cursor, "Total", font=FONT_BOLD, size=10, align="right")
        painter.text(
            569, cursor, _money(order.total), font=FONT_BOLD, size=10, align="right"
        )

    def _draw_table_cell(
        self,
        painter: _Painter,
        left: float,
        right: float,
        top: float,
        height: float,
        value: str,
        bold: bool,
    ) -> None:
        painter.rect(
            left,
            top,
            right - left,
            height,
            fill=white,
            stroke=black,
            line_width=1,
        )
        painter.text(
            (left + right) / 2,
            top + 7,
            value,
            font=FONT_BOLD if bold else FONT_REGULAR,
            size=10,
            align="center",
        )

    def _draw_total_row(
        self, painter: _Painter, label: str, value: str, top: float
    ) -> None:
        painter.text(491, top, label, font=FONT_BOLD, size=10, align="right")
        painter.rect(494, top - 3, 76, 17, fill=white, stroke=black, line_width=1)
        painter.text(568, top, value, font=FONT_REGULAR, size=10, align="right")

    # ---- Nota, solicitante y firma ---------------------------------------

    def _draw_closing(
        self, painter: _Painter, order: PurchaseOrder, equipment_bottom: float
    ) -> None:
        cursor = equipment_bottom + 6
        for line in _wrap(f"Nota: {NOTE_TEXT}", FONT_SERIF_BOLD, 13, 300):
            painter.text(38, cursor, line, font=FONT_SERIF_BOLD, size=13)
            cursor += 13

        requested_top = max(cursor + 10, 560)
        painter.text(25, requested_top, "Solicitado por :", font=FONT_BOLD, size=10)
        painter.text(
            104, requested_top, order.requested_by_name, font=FONT_REGULAR, size=11
        )

        signature_top = min(requested_top + 50, 645)
        painter.line(60, signature_top, 300, signature_top, width=0.5, color=BOX_BORDER)
        painter.text(
            180,
            signature_top + 4,
            SIGNATURE_LABEL,
            font=FONT_REGULAR,
            size=10,
            align="center",
        )

    # ---- Footer -----------------------------------------------------------

    def _draw_footer(
        self, painter: _Painter, template: DocumentTemplate, printed_at: datetime
    ) -> None:
        painter.text(
            20, 670, f"Impreso: {_printed_at(printed_at)}", font=FONT_BOLD, size=10
        )
        painter.line(24, 692.5, 589, 692.5, width=1, color=FOOTER_RULE_COLOR)
        painter.text(
            PAGE_WIDTH / 2,
            698,
            template.address,
            font=FONT_REGULAR,
            size=10,
            align="center",
            color=MUTED_COLOR,
        )
        painter.text(
            PAGE_WIDTH / 2,
            708,
            template.email,
            font=FONT_REGULAR,
            size=10,
            align="center",
            color=MUTED_COLOR,
        )
