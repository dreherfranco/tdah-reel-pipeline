"""
═══════════════════════════════════════════════════════════════
FASE 1 — Ingesta y extracción del PDF conceptual
═══════════════════════════════════════════════════════════════

Objetivo:
  Procesar el PDF fuente y extraer de forma estructurada:
  - Tema central del documento
  - Tres ideas más importantes
  - Una idea principal para el video
  - Palabras clave
  - Tono deseado

Herramienta: pypdf (extracción de texto) + LLM (análisis semántico).

Justificación IHM:
  Esta fase simula la 'percepción selectiva' del diseñador: del
  universo de información del PDF, el sistema extrae únicamente
  lo que es relevante para construir un mensaje atencional breve.
  Sin esta selección, todas las fases posteriores heredarían ruido.

Salida (JSON):
  {
    "tema_central": "...",
    "ideas_principales": ["...", "...", "..."],
    "idea_para_video": "...",
    "palabras_clave": ["...", "..."],
    "tono_deseado": "..."
  }
═══════════════════════════════════════════════════════════════
"""
import json
from pathlib import Path

from utils.pdf_reader import extract_text_from_pdf, get_pdf_metadata
from utils.llm_client import call_llm_json
import config


SYSTEM_PROMPT = """
Sos un experto en diseño de contenido audiovisual y procesamiento de documentos.
Tu tarea es analizar un documento y extraer la información esencial para
producir un video corto de 10 segundos orientado a usuarios con TDAH.

REGLAS ESTRICTAS:
1. Responder ÚNICAMENTE con JSON válido, sin texto adicional ni bloques markdown.
2. El campo "idea_para_video" debe ser UNA SOLA ORACIÓN de máximo 12 palabras.
3. Las "palabras_clave" deben ser entre 5 y 8 términos concretos.
4. El "tono_deseado" debe ser uno de: empático, urgente, motivador, educativo, sorpresivo.
5. No inventar información que no esté en el documento.

FORMATO DE RESPUESTA:
{
  "tema_central": "descripción del tema principal del documento en 1-2 oraciones",
  "ideas_principales": [
    "primera idea importante del documento",
    "segunda idea importante del documento",
    "tercera idea importante del documento"
  ],
  "idea_para_video": "la idea más poderosa en máximo 12 palabras",
  "palabras_clave": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"],
  "tono_deseado": "empático|urgente|motivador|educativo|sorpresivo"
}
""".strip()


def run(pdf_path: str | Path) -> dict:
    """
    Ejecuta la Fase 1: extrae y estructura el contenido del PDF.

    Args:
        pdf_path: Ruta al archivo PDF a procesar.

    Returns:
        Diccionario con tema central, ideas, palabras clave y tono.
    """
    pdf_path = Path(pdf_path)

    if config.VERBOSE:
        meta = get_pdf_metadata(pdf_path)
        print(f"  📄 PDF: {meta['title']} | {meta['pages']} páginas | {meta['size_kb']} KB")

    # Extracción del texto crudo
    raw_text = extract_text_from_pdf(pdf_path)

    if config.VERBOSE:
        print(f"  📝 Texto extraído: {len(raw_text):,} caracteres")

    # Llamada al LLM para análisis semántico
    user_prompt = f"""
Analizá el siguiente documento y extraé la información según el formato solicitado.

DOCUMENTO:
{raw_text[:8000]}
""".strip()

    result = call_llm_json(SYSTEM_PROMPT, user_prompt)

    # Guardar resultado
    output_file = config.OUTPUT_DIR / "phase1_extraction.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        print(f"  ✅ Extracción guardada en: {output_file}")
        print(f"  🎯 Idea para el video: {result.get('idea_para_video', 'N/A')}")

    return result
