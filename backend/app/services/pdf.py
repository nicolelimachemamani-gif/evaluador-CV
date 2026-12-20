import io

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class PdfInvalido(ValueError):
    pass


def extraer_texto_pdf(contenido: bytes) -> str:
    """Extrae el texto de un PDF. Falla si el PDF es escaneado (sin texto) o está dañado."""
    try:
        lector = PdfReader(io.BytesIO(contenido))
        texto = "\n".join((pagina.extract_text() or "") for pagina in lector.pages)
    except (PdfReadError, ValueError) as e:
        raise PdfInvalido("No se pudo leer el PDF. ¿Está dañado o protegido?") from e
    texto = texto.strip()
    if len(texto) < 50:
        raise PdfInvalido(
            "El PDF casi no tiene texto. Si es una imagen escaneada, exporta tu CV como PDF de texto."
        )
    return texto
