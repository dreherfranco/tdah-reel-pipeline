"""
utils/pdf_reader.py — Extracción de texto plano desde un archivo PDF.

Usa pypdf para extraer el contenido textual página por página.
El resultado se devuelve como un string único, que luego será
procesado por el LLM en la Fase 1.
"""
from pathlib import Path
from pypdf import PdfReader


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """
    Lee un PDF y devuelve su contenido textual completo como string.

    Args:
        pdf_path: Ruta al archivo PDF.

    Returns:
        Texto extraído del PDF (todas las páginas concatenadas).

    Raises:
        FileNotFoundError: Si el PDF no existe en la ruta indicada.
        ValueError: Si el PDF no contiene texto extraíble.
    """
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el PDF: {path}")

    reader = PdfReader(str(path))

    if len(reader.pages) == 0:
        raise ValueError("El PDF no contiene páginas.")

    pages_text = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and text.strip():
            pages_text.append(f"[Página {i + 1}]\n{text.strip()}")

    full_text = "\n\n".join(pages_text)

    if not full_text.strip():
        raise ValueError(
            "No se pudo extraer texto del PDF. "
            "El archivo podría ser un PDF de imágenes escaneadas sin capa de texto."
        )

    return full_text


def get_pdf_metadata(pdf_path: str | Path) -> dict:
    """
    Devuelve metadatos básicos del PDF (título, autor, páginas).

    Args:
        pdf_path: Ruta al archivo PDF.

    Returns:
        Diccionario con título, autor, número de páginas y tamaño en bytes.
    """
    path = Path(pdf_path)
    reader = PdfReader(str(path))
    meta = reader.metadata or {}

    return {
        "title":  meta.get("/Title", "Sin título"),
        "author": meta.get("/Author", "Desconocido"),
        "pages":  len(reader.pages),
        "size_kb": round(path.stat().st_size / 1024, 1),
    }
