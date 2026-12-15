from dataclasses import dataclass

from backend.core.config import settings

# Fixed texts of the official document: they are not edited from the app.
CONFIRMATION_TEXT = (
    "En confirmación a nuestras conversaciones telefónicas, agradeceremos "
    "suministrar la unidad descrita a continuación de acuerdo a los términos "
    "establecidos en la presente Orden de Compra"
)
NOTE_TEXT = (
    "Favor de no entregar la unidad y/o Equipo hasta recibir una instrucción "
    "por escrito de nuestra parte."
)
DOCUMENT_TITLE = "Orden de compra"
SIGNATURE_LABEL = "Firma"


@dataclass(frozen=True, slots=True)
class DocumentTemplate:
    """Company data stamped on the PDF; it is configurable."""

    company_name: str
    logo_url: str
    address: str
    email: str


def build_template() -> DocumentTemplate:
    return DocumentTemplate(
        company_name=settings.template.company_name,
        logo_url=settings.template.logo_url,
        address=settings.template.address,
        email=settings.template.email,
    )
