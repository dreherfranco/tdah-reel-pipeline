# Arquitectura del pipeline

## Principio de diseño

Este pipeline extiende la arquitectura NEXIA GCP Reel Factory añadiendo
una capa de **control cognitivo** específica para usuarios con TDAH.

NEXIA controla consistencia **visual** (el personaje no cambia de ropa).  
Este pipeline controla consistencia **cognitiva** (la carga de procesamiento
no varía entre escenas, evitando que el usuario deba re-calibrar su atención).

## Flujo de datos entre fases

```
PDF
 │
 ▼
[F1] phase1_extraction.py
     → phase1_extraction.json
       { tema_central, ideas_principales, idea_para_video,
         palabras_clave, tono_deseado }
 │
 ▼
[F2] phase2_hook_injector.py
     → phase2_hook.json
       { hooks_candidatos, hook_seleccionado,
         criterio_seleccion, frases_por_escena }
 │
 ├──▶ [F3] phase3_psych_mapping.py
 │         → phase3_psych_mapping.json
 │           { mapeo: [ {recurso, concepto_psicologico, mecanismo} ] }
 │
 ▼
[F4] phase4_scene_bible.py
     → phase4_scene_bible.json
       {
         visual: { ambiente, camara, restricciones_negativas },
         tdah: { max_words, max_elements, contrast, palette, ... },
         escenas: [ { id, frase, descripcion, prompt_tecnico_en } ]
       }
 │
 ▼
[F5] phase5_visual_refs.py
     → ref_scene_1.png, ref_scene_2.png, ref_scene_3.png
     → phase5_refs.json
 │
 ▼
[F6] phase6_video.py
     → raw_scene_N.mp4 (clip crudo de Runway/Veo)
     → clip_scene_N.mp4 (recortado a 3s con FFmpeg)
     → phase6_clips.json
 │
 ├──▶ [F7] phase7_audio.py
 │         → audio_scene_N.mp3
 │         → audio_full.mp3 (locución concatenada)
 │         → phase7_audio.json
 │
 ▼
[F8] phase8_qa.py
     → phase8_qa_report.json
       { scenes: [ {scores, aprobado} ], reel_aprobado,
         escenas_para_regenerar }
 │
 ▼
[main.py] _compose_final_reel()
     → final_reel_raw.mp4  (clips concatenados)
     → final_reel.mp4      (con audio, normalizado 9:16 24fps)
```

## TDAH Scene Bible — estructura JSON

```json
{
  "visual": {
    "ambiente": "descripción del fondo",
    "camara": { "aspecto": "9:16", "lente": "35mm", "estilo": "..." },
    "restricciones_negativas": ["no text artifacts", "no clutter", ...]
  },
  "tdah": {
    "max_words_on_screen": 5,
    "max_visual_elements": 3,
    "contrast_ratio_min": 7.0,
    "color_palette": ["#FF3B30", "#FFFFFF", "#1C1C1E"],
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
      "frase_pantalla": "Tu cerebro no falla.",
      "descripcion_visual": "...",
      "prompt_tecnico_en": "Vertical 9:16 cinematic clip..."
    }
  ]
}
```

## QA — dimensiones evaluadas

| # | Dimensión | Origen | Pregunta de control |
|---|-----------|--------|---------------------|
| 1 | identidad | NEXIA | ¿El elemento principal es consistente? |
| 2 | ambiente | NEXIA | ¿El fondo respeta las restricciones? |
| 3 | fisica | NEXIA | ¿El movimiento es plausible? |
| 4 | camara | NEXIA | ¿El encuadre es 9:16? |
| 5 | texto | NEXIA | ¿Sin artefactos de texto? |
| 6 | duracion | NEXIA | ¿3 segundos exactos? |
| 7 | carga_cognitiva | **TDAH-First** | ¿≤3 elementos simultáneos? |
| 8 | saliencia | **TDAH-First** | ¿Elemento principal ≥40% del frame? |
| 9 | recompensa | **TDAH-First** | ¿Micro-refuerzo al cerrar la escena? |
| 10 | legibilidad | **TDAH-First** | ¿≤5 palabras y contraste ≥7:1? |
