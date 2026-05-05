# Guía de instalación y configuración

## Requisitos previos

Antes de empezar, instalá los siguientes programas:

| Programa | Link | Para qué |
|----------|------|----------|
| Python 3.10+ | python.org/downloads | Lenguaje del pipeline |
| Visual Studio Code | code.visualstudio.com | Editor de código |
| FFmpeg | github.com/BtbN/FFmpeg-Builds | Unir y recortar videos |
| Git | git-scm.com/download/win | Control de versiones |

### Instalar FFmpeg en Windows

1. Descargá `ffmpeg-master-latest-win64-gpl.zip` desde github.com/BtbN/FFmpeg-Builds
2. Descomprimilo en `C:\ffmpeg`
3. Abrí el menú Inicio → buscá "Variables de entorno" → Variables del sistema
4. Editá la variable `Path` → Nuevo → escribí `C:\ffmpeg\bin`
5. Aceptar en todo y reiniciar la terminal

Verificar que funciona:
```bash
ffmpeg -version
```

---

## Instalación del proyecto

```bash
# 1. Clonar o descomprimir el proyecto
cd tdah-reel-pipeline

# 2. Crear entorno virtual
python -m venv venv

# 3. Activarlo (Windows)
venv\Scripts\activate

# 4. Instalar dependencias
pip install -r requirements.txt
```

---

## Configuración de claves de API

Copiá el archivo de plantilla:
```bash
cp .env.example .env
```

Abrí `.env` y completá las claves necesarias:

### Claves obligatorias

**Groq** (LLM gratuito — Fases 1, 2, 3, 4, 8):
- Registrarse en **console.groq.com** con Google o email
- API Keys → Create API Key
- Clave empieza con `gsk_...`

```
GROQ_API_KEY=gsk_...tu-clave
LLM_PROVIDER=groq
```

### Claves opcionales

**Magic Hour** (video — Fase 6):
- Registrarse en **magichour.ai** (sin tarjeta)
- Ir a **magichour.ai/developer** → Create API Key
- 400 créditos gratis al registrarse + 100 diarios
- Nota: el free tier genera video a 480p con el modelo `ltx-2`

```
MAGIC_HOUR_API_KEY=tu-clave
```

**Pollinations.AI** (imágenes — Fase 5):
- No requiere registro ni clave
- Funciona automáticamente sin configuración

**gTTS** (audio — Fase 7):
- No requiere registro ni clave
- Configurar en `.env`:
```
TTS_PROVIDER=gtts
```

### Archivo `.env` completo de ejemplo

```
GROQ_API_KEY=gsk_...
MAGIC_HOUR_API_KEY=mh_...
LLM_PROVIDER=groq
VIDEO_PROVIDER=magic_hour
TTS_PROVIDER=gtts
OUTPUT_DIR=./output
VERBOSE=true
```

> ⚠️ Nunca subir el archivo `.env` al repositorio. Ya está incluido en `.gitignore`.

---

## Cómo correr el proyecto

### Opción A — Pipeline completo (todas las fases)

```bash
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --verbose
```

### Opción B — Fase por fase (recomendado para testing)

```bash
# Fase 1 — Extracción del PDF
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 1 --verbose

# Fase 2 — Hook Injector
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 2 --verbose

# Fase 3 — Mapeo psicológico IHM
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 3 --verbose

# Fase 4 — TDAH Scene Bible
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 4 --verbose

# Fase 5 — Imágenes de referencia (sin clave)
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 5 --verbose

# Fase 6 — Generación de video (requiere Magic Hour)
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 6 --verbose

# Fase 7 — Audio y voz
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 7 --verbose

# Fase 8 — Cognitive Load QA
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 8 --verbose
```

### Opción C — Componer el reel final con clips ya generados

Si la Fase 6 ya corrió y no querés gastar más créditos:

```bash
python compose.py
```

---

## Dónde encontrar los resultados

Todos los outputs se guardan en la carpeta `output/`:

```
output/
├── phase1_extraction.json      → Tema, ideas y keywords extraídos del PDF
├── phase2_hook.json            → 3 hooks candidatos y el seleccionado
├── phase3_psych_mapping.json   → Mapeo de los 12 conceptos IHM
├── phase4_scene_bible.json     → Scene Bible completa con prompts técnicos
├── phase5_refs.json            → Metadata de imágenes de referencia
├── ref_scene_1.png             → Imagen de referencia escena 1
├── ref_scene_2.png             → Imagen de referencia escena 2
├── ref_scene_3.png             → Imagen de referencia escena 3
├── phase6_clips.json           → Metadata de clips generados
├── raw_scene_1.mp4             → Clip crudo escena 1 (de Magic Hour)
├── clip_scene_1.mp4            → Clip recortado a 3s (FFmpeg)
├── raw_scene_2.mp4
├── clip_scene_2.mp4
├── raw_scene_3.mp4
├── clip_scene_3.mp4
├── phase7_audio.json           → Metadata de audio
├── audio_scene_1.mp3           → Locución escena 1
├── audio_scene_2.mp3           → Locución escena 2
├── audio_scene_3.mp3           → Locución escena 3
├── audio_full.mp3              → Locución completa
├── phase8_qa_report.json       → Reporte QA con scores por dimensión
├── final_reel_raw.mp4          → Clips unidos sin audio
└── final_reel.mp4              ← RESULTADO FINAL del reel
```

**El archivo más importante es `output/final_reel.mp4`** — es el reel completo de 9-10 segundos listo para reproducir.

---

## Cómo testear

### Test rápido (solo LLM, sin APIs de video)

Corré las fases 1 a 4 y la 8. Solo necesitás la clave de Groq:

```bash
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 1 --verbose
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 2 --verbose
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 3 --verbose
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 4 --verbose
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --phase 8 --verbose
```

Verificar que se generaron los JSONs:
```bash
dir output
```

### Test completo (todas las fases)

Requiere claves de Groq y Magic Hour:

```bash
python main.py --pdf Economia_de_la_Atencion_IHM.pdf --verbose
```

### Verificar el reel final

```bash
# Abrir el video directamente
start output\final_reel.mp4
```

---

## Solución de problemas frecuentes

| Error | Causa | Solución |
|-------|-------|----------|
| `GROQ_API_KEY no configurada` | Falta la clave en `.env` | Agregar `GROQ_API_KEY=gsk_...` al `.env` |
| `ffmpeg not found` | FFmpeg no está en el PATH | Revisar el paso de instalación de FFmpeg |
| `No module named 'groq'` | Dependencias no instaladas | Correr `pip install -r requirements.txt` |
| `429 RESOURCE_EXHAUSTED` | Límite de API alcanzado | Esperar unos minutos y volver a intentar |
| `Resolution not available` | Free tier de Magic Hour | Asegurarse de usar `resolution="480p"` en phase6 |
| `Connection aborted` | Error de red en Pollinations | Volver a correr la fase 5, reintenta automáticamente |
