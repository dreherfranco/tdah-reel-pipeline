"""
═══════════════════════════════════════════════════════════════
FASE 2 — Síntesis del mensaje + Attention Hook Injector
═══════════════════════════════════════════════════════════════

Objetivo:
  Transformar la extracción del PDF en un mensaje único y memorable,
  generando 3 hooks candidatos y seleccionando el óptimo según
  criterios cognitivos de IHM aplicados a TDAH.

Herramienta: LLM con cadena de prompts (no un único prompt largo).

Justificación IHM:
  NOVEDAD y QUIEBRE DE EXPECTATIVA — el hook no informa al usuario,
  lo interrumpe. Para un usuario con TDAH, el primer frame debe
  activar el sistema de alerta (red atencional ejecutiva dorsal)
  antes de que el modo por defecto (DMN) capture la atención.

  EMOCIÓN — los hooks que activan emociones positivas (autoafirmación,
  sorpresa, identificación) generan apertura cognitiva: el usuario
  baja la guardia y está más receptivo al mensaje central.

Salida (JSON):
  {
    "hooks_candidatos": [
      {"hook": "...", "puntuacion": 8, "razon": "..."},
      {"hook": "...", "puntuacion": 6, "razon": "..."},
      {"hook": "...", "puntuacion": 5, "razon": "..."}
    ],
    "hook_seleccionado": "...",
    "criterio_seleccion": "...",
    "frases_por_escena": {
      "escena_1": "...",
      "escena_2": "...",
      "escena_3": "..."
    }
  }
═══════════════════════════════════════════════════════════════
"""
import json
from pathlib import Path

from utils.llm_client import call_llm_json
import config


SYSTEM_PROMPT = """
Sos un experto en diseño de comunicación para usuarios con TDAH y en copywriting
de alto impacto atencional.

Tu tarea es crear el mensaje central de un video de 10 segundos para usuarios con TDAH,
a partir de una idea extraída de un documento.

PRINCIPIOS OBLIGATORIOS para el hook:
- El hook NO informa: INTERRUMPE. Debe sorprender o generar identificación inmediata.
- Máximo 6 palabras en el hook principal.
- Debe activar emoción positiva (autoafirmación, esperanza, sorpresa constructiva).
- Evitar lenguaje técnico o abstracto.
- Las 3 frases por escena deben ser progresivas: hook → desarrollo → cierre memorable.

CRITERIOS DE PUNTUACIÓN (1-10) para cada hook:
- Brevedad: ≤6 palabras = 10 puntos
- Impacto emocional: ¿genera identificación en TDAH?
- Saliencia: ¿interrumpe el scroll o pasa desapercibido?
- Claridad: ¿se entiende en 1 segundo?

RESPONDER ÚNICAMENTE CON JSON VÁLIDO, sin texto adicional.

FORMATO:
{
  "hooks_candidatos": [
    {"hook": "texto del hook", "puntuacion": 9, "razon": "por qué funciona"},
    {"hook": "texto del hook", "puntuacion": 7, "razon": "por qué funciona menos"},
    {"hook": "texto del hook", "puntuacion": 5, "razon": "por qué es el más débil"}
  ],
  "hook_seleccionado": "el hook con mayor puntuación",
  "criterio_seleccion": "explicación de por qué este hook es el óptimo para TDAH",
  "frases_por_escena": {
    "escena_1": "hook (≤6 palabras, máximo impacto)",
    "escena_2": "desarrollo (≤7 palabras, el contraste o el problema)",
    "escena_3": "cierre (≤6 palabras, la solución o la afirmación final)"
  }
}
""".strip()


def run(extraction: dict) -> dict:
    """
    Ejecuta la Fase 2: genera hooks y selecciona el óptimo.

    Args:
        extraction: Resultado de la Fase 1 (dict con idea_para_video, etc.).

    Returns:
        Diccionario con hooks candidatos, hook seleccionado y frases por escena.
    """
    user_prompt = f"""
Generá 3 hooks candidatos para un video de 10 segundos orientado a usuarios con TDAH.

DATOS DEL DOCUMENTO:
- Tema central: {extraction.get('tema_central', '')}
- Idea para el video: {extraction.get('idea_para_video', '')}
- Ideas principales: {', '.join(extraction.get('ideas_principales', []))}
- Tono deseado: {extraction.get('tono_deseado', 'empático')}
- Palabras clave: {', '.join(extraction.get('palabras_clave', []))}

Generá los 3 hooks, evaluálos con los criterios indicados y seleccioná el mejor.
Luego creá las 3 frases correspondientes a las 3 escenas del video.
""".strip()

    result = call_llm_json(SYSTEM_PROMPT, user_prompt)

    # Guardar resultado
    output_file = config.OUTPUT_DIR / "phase2_hook.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        print(f"  🎣 Hook seleccionado: \"{result.get('hook_seleccionado', 'N/A')}\"")
        frases = result.get("frases_por_escena", {})
        for escena, frase in frases.items():
            print(f"  📝 {escena}: \"{frase}\"")
        print(f"  ✅ Hook guardado en: {output_file}")

    return result
