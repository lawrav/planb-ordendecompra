"""Typefaces embedded in the official PDF.

The document follows the typefaces of the design system
(`docs/architecture/DESIGN.md`): Schibsted Grotesk for the title and the
section headings, Commissioner for the body and the labels, and Source Code
Pro for the data that needs exact alignment (RFC, contract number, serial
number and amounts).

The TTF files travel with the backend and are embedded in the generated PDF.
When a file is missing the document falls back to the base fonts of ReportLab
instead of failing.
"""

from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONTS_DIR = Path(__file__).parent / "fonts"

DISPLAY = "PlanBDisplay"
DISPLAY_BOLD = "PlanBDisplay-Bold"
BODY = "PlanBBody"
BODY_BOLD = "PlanBBody-Bold"
MONO = "PlanBMono"
MONO_BOLD = "PlanBMono-SemiBold"

_FONT_FILES = {
    DISPLAY: "SchibstedGrotesk-Regular.ttf",
    DISPLAY_BOLD: "SchibstedGrotesk-Bold.ttf",
    BODY: "Commissioner-Regular.ttf",
    BODY_BOLD: "Commissioner-Bold.ttf",
    MONO: "SourceCodePro-Regular.ttf",
    MONO_BOLD: "SourceCodePro-SemiBold.ttf",
}

_FALLBACK = {
    DISPLAY: "Helvetica",
    DISPLAY_BOLD: "Helvetica-Bold",
    BODY: "Helvetica",
    BODY_BOLD: "Helvetica-Bold",
    MONO: "Courier",
    MONO_BOLD: "Courier-Bold",
}


def _register_fonts() -> dict[str, str]:
    """Registers the embedded typefaces and returns the usable font names."""
    usable: dict[str, str] = {}
    for name, file_name in _FONT_FILES.items():
        path = FONTS_DIR / file_name
        try:
            pdfmetrics.registerFont(TTFont(name, str(path)))
        except Exception:  # noqa: BLE001 - a missing file must not break the PDF
            usable[name] = _FALLBACK[name]
        else:
            usable[name] = name
    return usable


_FONTS = _register_fonts()


def font(name: str) -> str:
    """Returns the ReportLab name of a typeface, with the fallback applied."""
    return _FONTS.get(name, name)
