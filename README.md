# 🧠 TDAH-First Reel Pipeline

> **Trabajo Práctico — Interfaz Hombre-Máquina 2026**  
> Docentes: Mg. Díaz, Santiago R. | BioIng. Hadad, A.

Pipeline automatizado de generación de video corto (8–15 segundos) diseñado específicamente para usuarios con TDAH, a partir de un PDF conceptual como fuente de conocimiento.

---

## ¿Qué hace este proyecto?

Toma un PDF conceptual, extrae su idea central y genera automáticamente un reel de video de 10 segundos optimizado para captar la atención de usuarios con TDAH. Cada decisión de diseño está justificada con conceptos de psicología cognitiva e IHM.

**PDF fuente usado:** `Economia_de_la_Atencion_IHM.pdf`  
**Resultado final:** `output/final_reel.mp4`

---

## Innovación principal: TDAH Scene Bible + Cognitive Load QA

La arquitectura extiende el pipeline NEXIA GCP Reel Factory agregando dos capas nuevas:

**TDAH Scene Bible** — igual que NEXIA evita que el modelo reinvente el mundo visual entre escenas, este pipeline evita que el video reinvente la carga cognitiva. Define restricciones cognitivas cuantitativas que heredan todos los prompts:

```json
{
  "max_words_on_screen": 5,
  "max_visual_elements": 3,
  "contrast_ratio_min": 7.0,
  "reward_signal_every_n_seconds": 2,
  "audio_voice_delay_seconds": 0.5
}
```

**Cognitive Load QA** — extiende el QA visual de NEXIA con 4 dimensiones cognitivas nuevas: carga cognitiva, saliencia, recompensa y legibilidad.

---

## Flujo del pipeline

```
PDF conceptual
      ↓
Fase 1 — Extracción (pypdf + Groq/Llama)
      ↓
Fase 2 — Attention Hook Injector (Groq/Llama)
      ↓
Fase 3 — Traducción psicológica IHM (Groq/Llama)
      ↓
Fase 4 — TDAH Scene Bible (Groq/Llama)
      ↓
Fase 5 — Referencias visuales (Pollinations.AI/FLUX)
      ↓
Fase 6 — Generación de video (Magic Hour/LTX-2)
      ↓
Fase 7 — Voz y audio (gTTS)
      ↓
Fase 8 — Cognitive Load QA (Groq/Llama)
      ↓
compose.py — Reel final (FFmpeg)
      ↓
output/final_reel.mp4
```

---

## Herramientas utilizadas

| Fase | Herramienta | Costo |
|------|-------------|-------|
| 1, 2, 3, 4, 8 | Groq — Llama 3.3 70B | Gratis |
| 5 | Pollinations.AI — FLUX | Gratis, sin registro |
| 6 | Magic Hour — LTX-2 | Gratis (400 créditos iniciales) |
| 7 | gTTS — Google TTS | Gratis, sin registro |
| Post | FFmpeg | Gratis, open source |

---

## Estructura del proyecto

```
tdah-reel-pipeline/
├── main.py                    # Orquestador principal
├── compose.py                 # Composición del reel final
├── config.py                  # Configuración y variables de entorno
├── requirements.txt
├── .env.example               # Plantilla de variables (sin claves)
├── SETUP.md                   # Guía detallada de instalación
│
├── phases/
│   ├── phase1_extraction.py   # Extracción del PDF
│   ├── phase2_hook_injector.py
│   ├── phase3_psych_mapping.py
│   ├── phase4_scene_bible.py
│   ├── phase5_visual_refs.py
│   ├── phase6_video.py
│   ├── phase7_audio.py
│   └── phase8_qa.py
│
├── utils/
│   ├── pdf_reader.py
│   ├── llm_client.py          # Soporta Groq, Gemini, Anthropic, OpenAI
│   └── ffmpeg_utils.py
│
├── prompts/                   # System prompts documentados
└── output/                    # Resultados generados (ignorado por git)
```

---

## Instalación rápida

```bash
# Crear entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS/Linux

# Instalar dependencias
pip install -r requirements.txt

# Configurar claves
cp .env.example .env
# Editar .env con tu clave de Groq (console.groq.com)
```

Ver **[SETUP.md](SETUP.md)** para la guía completa de instalación y configuración.

---

## Uso rápido

```bash
# Pipeline completo
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --verbose

# Fase específica
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 1 --verbose

# Componer reel con clips ya generados
python compose.py
```

---

## Conceptos psicológicos aplicados

| Concepto IHM | Fase donde se aplica |
|---|---|
| Atención selectiva | Fase 2 — Hook Injector |
| Saliencia visual | Fase 4 — Scene Bible (contraste ≥7:1) |
| Carga cognitiva | Fase 4 — Scene Bible (máx. 3 elementos) |
| Memoria de trabajo | Fase 4 — Scene Bible (máx. 5 palabras) |
| Recompensa inmediata | Fase 4 + Fase 8 QA |
| Novedad | Fase 2 — quiebre de expectativa |
| Emoción | Fase 2 — autoafirmación en el hook |
| Jerarquía visual | Fase 5 — composición de frames |
| Legibilidad | Fase 8 — QA contraste y tipografía |
| Reducción de fricción | Fase 6 — microescenas independientes |

---

## Bibliografía

- NIMH — ADHD: https://www.nimh.nih.gov/health/topics/attention-deficit-hyperactivity-disorder-adhd
- NEXIA GCP Reel Factory — Arquitectura v1.0 (PDF adjunto)
- Miller, G.A. (1956) — "The magical number seven" — Psychological Review
- Groq API: https://console.groq.com/docs
- Magic Hour API: https://docs.magichour.ai
- Pollinations.AI: https://pollinations.ai
