"""
═══════════════════════════════════════════════════════════════
FASE 4 — TDAH Scene Bible
═══════════════════════════════════════════════════════════════

Objetivo:
  Generar el objeto JSON "Scene Bible" que será heredado por
  todos los prompts técnicos de las fases de generación.

  Extiende el concepto de Scene Bible de NEXIA GCP Reel Factory
  añadiendo una dimensión cognitiva específica para TDAH:
  restricciones sobre carga cognitiva, saliencia, contraste
  y señales de recompensa, además de las restricciones visuales.

Herramienta: LLM + valores hardcodeados de config.py.

Innovación respecto a NEXIA:
  El pipeline NEXIA controla consistencia VISUAL (el personaje
  no cambia de ropa). Esta fase controla consistencia COGNITIVA:
  la carga de procesamiento no varía entre escenas, evitando
  que el usuario con TDAH deba re-calibrar su atención.

Salida (JSON — scene_bible.json):
  {
    "visual": { personaje, ambiente, camara, restricciones },
    "tdah": { max_palabras, contraste, paleta, fuente, recompensa },
    "escenas": [ { id, frase, descripcion_visual, prompt_tecnico } ]
  }
═══════════════════════════════════════════════════════════════
"""
import json
from pathlib import Path

from utils.llm_client import call_llm_json
import config


SYSTEM_PROMPT = """
Sos un director de arte especializado en contenido audiovisual para usuarios con TDAH
y en arquitecturas de generación de video con IA.

Tu tarea es construir la "TDAH Scene Bible": un objeto JSON que será compartido
por todas las escenas del video y heredado por cada prompt técnico enviado al modelo
de generación de video (Veo / Runway).

ESTRUCTURA OBLIGATORIA DEL JSON:
{
  "visual": {
    "ambiente": "descripción del fondo/entorno",
    "camara": { "aspecto": "9:16", "lente": "35mm", "estilo": "..." },
    "restricciones_negativas": ["no X", "no Y", ...]
  },
  "tdah": {
    "max_words_on_screen": 5,
    "max_visual_elements": 3,
    "contrast_ratio_min": 7.0,
    "color_palette": ["#hex1", "#hex2", "#hex3"],
    "font": "Inter Bold",
    "font_size_min_px": 48,
    "motion_type": "purposeful_not_random",
    "reward_signal_every_n_seconds": 2,
    "audio_voice_delay_seconds": 0.5
  },
  "escenas": [
    {
      "id": 1,
      "tiempo": "0s-3s",
      "rol": "hook",
      "frase_pantalla": "...",
      "descripcion_visual": "descripción detallada para el director",
      "prompt_tecnico_en": "prompt en inglés listo para enviar a Veo/Runway"
    },
    { "id": 2, ... },
    { "id": 3, ... }
  ]
}

REGLAS PARA prompt_tecnico_en:
- Siempre en inglés
- Incluir: aspecto 9:16, duración 3s, descripción del plano, acción, cámara
- Incluir restricciones negativas heredadas de visual.restricciones_negativas
- Formato: "Vertical 9:16 cinematic clip. [descripción]. Camera: [cámara]. No [restricciones]."

RESPONDER ÚNICAMENTE CON JSON VÁLIDO.
""".strip()


def run(extraction: dict, hook_data: dict) -> dict:
    """
    Ejecuta la Fase 4: construye la TDAH Scene Bible completa.

    Args:
        extraction: Resultado Fase 1 (tema, tono, palabras clave).
        hook_data:  Resultado Fase 2 (hook + frases por escena).

    Returns:
        Diccionario con la Scene Bible completa.
    """
    frases = hook_data.get("frases_por_escena", {})

    user_prompt = f"""
Construí la TDAH Scene Bible para este video:

DATOS DEL VIDEO:
- Tema central: {extraction.get('tema_central', '')}
- Tono: {extraction.get('tono_deseado', 'empático')}
- Hook seleccionado: "{hook_data.get('hook_seleccionado', '')}"

FRASES DE CADA ESCENA:
- Escena 1 (Hook, 0-3s):       "{frases.get('escena_1', '')}"
- Escena 2 (Desarrollo, 3-7s): "{frases.get('escena_2', '')}"
- Escena 3 (Cierre, 7-10s):    "{frases.get('escena_3', '')}"

PARÁMETROS TDAH OBLIGATORIOS (no modificar):
- max_words_on_screen: {config.TDAH_MAX_WORDS_ON_SCREEN}
- max_visual_elements: {config.TDAH_MAX_VISUAL_ELEMENTS}
- contrast_ratio_min: {config.TDAH_MIN_CONTRAST_RATIO}
- color_palette: {config.TDAH_COLOR_PALETTE}
- font: "{config.TDAH_FONT}"
- font_size_min_px: {config.TDAH_FONT_SIZE_MIN}
- motion_type: "{config.TDAH_MOTION_TYPE}"
- reward_signal_every_n_seconds: {config.TDAH_REWARD_EVERY_N_SECONDS}
- audio_voice_delay_seconds: 0.5

Generá la Scene Bible completa con los 3 prompts técnicos en inglés.
""".strip()

    result = call_llm_json(SYSTEM_PROMPT, user_prompt)

    # Guardar
    output_file = config.OUTPUT_DIR / "phase4_scene_bible.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        escenas = result.get("escenas", [])
        print(f"  📖 Scene Bible generada: {len(escenas)} escenas")
        for esc in escenas:
            print(f"     Escena {esc.get('id')}: {esc.get('rol', '')} — \"{esc.get('frase_pantalla', '')}\"")
        tdah = result.get("tdah", {})
        print(f"  🧠 TDAH params: max_words={tdah.get('max_words_on_screen')} | "
              f"contraste={tdah.get('contrast_ratio_min')} | "
              f"elementos={tdah.get('max_visual_elements')}")
        print(f"  ✅ Scene Bible guardada en: {output_file}")

    return result
