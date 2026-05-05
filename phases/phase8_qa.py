"""
═══════════════════════════════════════════════════════════════
FASE 8 — Cognitive Load QA
═══════════════════════════════════════════════════════════════

Objetivo:
  Validar cada escena del reel contra 10 dimensiones de calidad:
  6 dimensiones originales de NEXIA + 4 nuevas dimensiones
  cognitivas específicas para TDAH.

  Si una escena falla, se registra para regeneración parcial
  (sin rehacer el reel completo — principio NEXIA).

Herramienta: LLM (evalúa los metadatos y parámetros del clip)
  + reglas cuantitativas (contraste, palabras, elementos).

Justificación IHM:
  La calidad no debe evaluarse "a ojo" solamente (consigna TP).
  Las 4 dimensiones cognitivas nuevas operacionalizan los
  conceptos de IHM en métricas concretas y medibles:

  NEXIA (6 dims):      TDAH-First (4 dims nuevas):
  ─ Identidad          ─ Carga cognitiva
  ─ Ambiente           ─ Saliencia del elemento principal
  ─ Física             ─ Señal de recompensa
  ─ Cámara             ─ Legibilidad (contraste + palabras)
  ─ Texto
  ─ Duración

Salida (JSON):
  {
    "scenes": [
      {
        "scene_id": 1,
        "scores": { dim: score, ... },
        "score_global": 0.87,
        "score_cognitivo": 0.91,
        "aprobado": true,
        "observaciones": "..."
      }
    ],
    "reel_aprobado": true,
    "escenas_para_regenerar": []
  }
═══════════════════════════════════════════════════════════════
"""
import json
from pathlib import Path

from utils.llm_client import call_llm_json
import config


# ── Dimensiones del QA ────────────────────────────────────────────────────────

DIMENSIONES_NEXIA = [
    "identidad",   # ¿El personaje/elemento principal es consistente?
    "ambiente",    # ¿El fondo y entorno son coherentes?
    "fisica",      # ¿El movimiento es plausible sin deformaciones?
    "camara",      # ¿El ángulo es compatible con la escena anterior?
    "texto",       # ¿No hay artefactos de texto o errores?
    "duracion",    # ¿El clip tiene la duración exacta requerida?
]

DIMENSIONES_TDAH = [
    "carga_cognitiva",  # ¿Hay ≤3 elementos visuales compitiendo?
    "saliencia",        # ¿El elemento principal ocupa ≥40% del frame?
    "recompensa",       # ¿La escena cierra con un micro-refuerzo visual?
    "legibilidad",      # ¿El texto tiene contraste ≥7:1 y ≤5 palabras?
]

SYSTEM_PROMPT = """
Sos un evaluador de calidad de contenido audiovisual especializado en IHM y TDAH.

Tu tarea es evaluar cada escena de un reel según 10 dimensiones de calidad.
No tenés acceso al video en sí: evaluás basándote en los metadatos, parámetros
de producción y la Scene Bible proporcionada.

DIMENSIONES A EVALUAR (score 0.0 a 1.0 por dimensión):

NEXIA (consistencia visual):
- identidad:  ¿El elemento principal es consistente con la Scene Bible?
- ambiente:   ¿El fondo respeta las restricciones visuales definidas?
- fisica:     ¿La descripción del movimiento es plausible físicamente?
- camara:     ¿El encuadre respeta el aspecto 9:16 y la especificación de cámara?
- texto:      ¿No hay instrucciones de texto en el prompt que generen artefactos?
- duracion:   ¿La duración objetivo es alcanzable con los parámetros dados?

TDAH (consistencia cognitiva):
- carga_cognitiva: ¿La descripción visual tiene ≤3 elementos simultáneos?
- saliencia:       ¿El elemento principal domina visualmente (≥40% del frame)?
- recompensa:      ¿La escena tiene un elemento de cierre positivo (micro-refuerzo)?
- legibilidad:     ¿La frase en pantalla tiene ≤5 palabras y alta legibilidad?

REGLAS:
- score = 1.0 → cumple perfectamente el criterio
- score = 0.7 → cumple con observaciones menores
- score < 0.6 → falla el criterio → la escena debe regenerarse
- score_global = promedio de las 10 dimensiones
- score_cognitivo = promedio solo de las 4 dimensiones TDAH
- aprobado = score_global ≥ 0.75 AND score_cognitivo ≥ 0.80

RESPONDER ÚNICAMENTE CON JSON VÁLIDO.

FORMATO DE RESPUESTA:
{
  "scenes": [
    {
      "scene_id": 1,
      "scores": {
        "identidad": 0.9, "ambiente": 0.85, "fisica": 0.9,
        "camara": 0.95, "texto": 0.9, "duracion": 1.0,
        "carga_cognitiva": 0.85, "saliencia": 0.8,
        "recompensa": 0.75, "legibilidad": 0.9
      },
      "score_global": 0.87,
      "score_cognitivo": 0.83,
      "aprobado": true,
      "observaciones": "comentario breve sobre puntos débiles si los hay"
    }
  ],
  "reel_aprobado": true,
  "escenas_para_regenerar": []
}
""".strip()


def run(scene_bible: dict, clips_data: dict, hook_data: dict) -> dict:
    """
    Ejecuta la Fase 8: Cognitive Load QA sobre todas las escenas.

    Args:
        scene_bible: Resultado Fase 4 (Scene Bible + TDAH params).
        clips_data:  Resultado Fase 6 (metadata de clips).
        hook_data:   Resultado Fase 2 (frases por escena).

    Returns:
        Diccionario con scores por escena y decisión de aprobación.
    """
    escenas_bible = scene_bible.get("escenas", [])
    clips         = clips_data.get("clips", [])
    frases        = hook_data.get("frases_por_escena", {})
    tdah          = scene_bible.get("tdah", {})

    # Construir resumen de cada escena para el evaluador
    escenas_summary = []
    for esc, clip in zip(escenas_bible, clips):
        escenas_summary.append({
            "id":               esc.get("id"),
            "rol":              esc.get("rol"),
            "frase_pantalla":   esc.get("frase_pantalla", ""),
            "palabras_en_frase": len(esc.get("frase_pantalla", "").split()),
            "descripcion_visual": esc.get("descripcion_visual", ""),
            "prompt_tecnico":   esc.get("prompt_tecnico_en", ""),
            "duracion_objetivo": config.SCENE_DURATION_S,
            "clip_generado":    clip.get("generated_api", False),
        })

    user_prompt = f"""
Evaluá el reel con las siguientes escenas:

SCENE BIBLE TDAH:
{json.dumps(tdah, ensure_ascii=False, indent=2)}

ESCENAS DEL REEL:
{json.dumps(escenas_summary, ensure_ascii=False, indent=2)}

UMBRALES DE APROBACIÓN:
- score_global mínimo: {config.QA_MIN_SCORE_GLOBAL}
- score_cognitivo mínimo: {config.QA_MIN_SCORE_COGNITIVE}
- max palabras en pantalla: {config.QA_MAX_WORDS_SCREEN}
- contraste mínimo: {config.QA_MIN_CONTRAST}
- max elementos visuales: {config.QA_MAX_VISUAL_ELEMENTS}

Evaluá las {len(escenas_summary)} escenas y determiná cuáles están aprobadas.
""".strip()

    result = call_llm_json(SYSTEM_PROMPT, user_prompt)

    # Guardar resultado
    output_file = config.OUTPUT_DIR / "phase8_qa_report.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        scenes = result.get("scenes", [])
        print(f"\n  {'═' * 50}")
        print(f"  📊 REPORTE DE CALIDAD — COGNITIVE LOAD QA")
        print(f"  {'═' * 50}")
        for sc in scenes:
            sid    = sc.get("scene_id")
            sg     = sc.get("score_global", 0)
            scog   = sc.get("score_cognitivo", 0)
            ok     = sc.get("aprobado", False)
            status = "✅ APROBADA" if ok else "❌ REGENERAR"
            print(f"  Escena {sid}: {status} | Global={sg:.2f} | Cognitivo={scog:.2f}")
            if sc.get("observaciones"):
                print(f"    ↳ {sc['observaciones']}")

        reel_ok = result.get("reel_aprobado", False)
        regen   = result.get("escenas_para_regenerar", [])
        print(f"  {'─' * 50}")
        print(f"  Reel final: {'✅ APROBADO' if reel_ok else '⚠️  PENDIENTE'}")
        if regen:
            print(f"  Escenas para regenerar: {regen}")
        print(f"  {'═' * 50}\n")
        print(f"  ✅ Reporte guardado en: {output_file}")

    return result
