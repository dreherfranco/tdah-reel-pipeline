"""
═══════════════════════════════════════════════════════════════
FASE 3 — Traducción psicológica del mensaje
═══════════════════════════════════════════════════════════════

Objetivo:
  Mapear cada recurso del video a un concepto psicológico de IHM.
  Esta fase NO genera contenido audiovisual: genera el fundamento
  teórico que justifica cada decisión de diseño del video.

Herramienta: LLM con prompt de análisis conceptual.

Justificación IHM:
  Evita que las decisiones de diseño sean arbitrarias o meramente
  estéticas. Cada elección (color, ritmo, tipografía, estructura)
  debe tener respaldo en psicología cognitiva o de la atención.

  Conceptos mínimos a cubrir según la consigna:
  - Atención selectiva      - Saliencia visual
  - Novedad / contraste     - Carga cognitiva
  - Memoria de trabajo      - Motivación
  - Recompensa inmediata    - Emoción
  - Legibilidad             - Jerarquía visual
  - Reducción de fricción

Salida (JSON):
  {
    "mapeo": [
      {
        "recurso": "nombre del recurso del video",
        "concepto_psicologico": "nombre del concepto IHM",
        "mecanismo": "cómo actúa este recurso sobre la atención del usuario"
      },
      ...
    ]
  }
═══════════════════════════════════════════════════════════════
"""
import json
from pathlib import Path

from utils.llm_client import call_llm_json
import config


SYSTEM_PROMPT = """
Sos un especialista en psicología cognitiva aplicada a Interfaz Hombre-Máquina (IHM).

Tu tarea es construir un mapeo explícito entre los recursos de un video corto
y los conceptos psicológicos que los justifican.

CONCEPTOS OBLIGATORIOS A CUBRIR (deben aparecer todos):
1. Atención selectiva
2. Saliencia visual
3. Novedad
4. Contraste
5. Carga cognitiva
6. Memoria de trabajo
7. Motivación
8. Recompensa inmediata
9. Emoción
10. Legibilidad
11. Jerarquía visual
12. Reducción de fricción

REGLAS:
- Cada concepto debe vincularse a un recurso concreto y observable del video.
- El campo "mecanismo" debe explicar el proceso psicológico en 1-2 oraciones.
- No usar el concepto como decoración: debe explicar cómo afecta la atención.
- Responder ÚNICAMENTE con JSON válido, sin texto adicional.

FORMATO:
{
  "mapeo": [
    {
      "recurso": "nombre del recurso visual o estructural del video",
      "concepto_psicologico": "nombre exacto del concepto IHM",
      "mecanismo": "descripción del proceso psicológico subyacente"
    }
  ]
}
""".strip()


def run(extraction: dict, hook_data: dict) -> dict:
    """
    Ejecuta la Fase 3: mapea recursos del video a conceptos de IHM.

    Args:
        extraction: Resultado de la Fase 1.
        hook_data:  Resultado de la Fase 2 (hook + frases por escena).

    Returns:
        Diccionario con el mapeo recurso → concepto psicológico.
    """
    frases = hook_data.get("frases_por_escena", {})

    user_prompt = f"""
Construí el mapeo psicológico completo para el siguiente video:

ESTRUCTURA DEL VIDEO:
- Duración: 10 segundos (3 escenas de ~3s)
- Público: usuarios con TDAH
- Formato: 9:16 vertical

ESCENAS Y FRASES:
- Escena 1 (Hook, 0-3s):    "{frases.get('escena_1', '')}"
- Escena 2 (Desarrollo, 3-7s): "{frases.get('escena_2', '')}"
- Escena 3 (Cierre, 7-10s): "{frases.get('escena_3', '')}"

RECURSOS VISUALES DEL VIDEO:
- Hook textual de alto impacto en el primer frame
- Paleta de alto contraste (#FF3B30, #FFFFFF, #1C1C1E)
- Máximo 5 palabras por escena en pantalla
- Tipografía Inter Bold ≥48px
- Máximo 3 elementos visuales simultáneos
- Corte de escena cada 3 segundos
- Figura central sobre fondo limpio (figura-fondo)
- Voz que empieza 0.5s después del texto
- Micro-refuerzo visual al cerrar cada escena
- Animación de entrada de texto (typewriter o fade)

Cubrí los 12 conceptos obligatorios, vinculando cada uno a un recurso concreto.
""".strip()

    result = call_llm_json(SYSTEM_PROMPT, user_prompt)

    # Guardar resultado
    output_file = config.OUTPUT_DIR / "phase3_psych_mapping.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        mapeo = result.get("mapeo", [])
        print(f"  🧠 Conceptos mapeados: {len(mapeo)}/12")
        for item in mapeo[:3]:
            print(f"     • {item.get('recurso', '')} → {item.get('concepto_psicologico', '')}")
        if len(mapeo) > 3:
            print(f"     ... y {len(mapeo) - 3} más")
        print(f"  ✅ Mapeo guardado en: {output_file}")

    return result
