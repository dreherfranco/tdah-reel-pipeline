"""
config.py — Configuración central del pipeline.
Lee variables del archivo .env y expone constantes usadas por todas las fases.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Rutas ─────────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./output"))
OUTPUT_DIR.mkdir(exist_ok=True)

PROMPTS_DIR = BASE_DIR / "prompts"

# ── Proveedores ───────────────────────────────────────────────────────────────
LLM_PROVIDER   = os.getenv("LLM_PROVIDER", "anthropic")   # anthropic | openai
VIDEO_PROVIDER = os.getenv("VIDEO_PROVIDER", "runway")     # runway | veo
TTS_PROVIDER   = os.getenv("TTS_PROVIDER", "azure")        # azure | elevenlabs

# ── Claves de API ─────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY         = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY            = os.getenv("OPENAI_API_KEY", "")
GEMINI_API_KEY            = os.getenv("GEMINI_API_KEY", "")
RUNWAY_API_KEY            = os.getenv("RUNWAY_API_KEY", "")
GOOGLE_CLOUD_PROJECT      = os.getenv("GOOGLE_CLOUD_PROJECT", "")
AZURE_SPEECH_KEY          = os.getenv("AZURE_SPEECH_KEY", "")
AZURE_SPEECH_REGION       = os.getenv("AZURE_SPEECH_REGION", "eastus")
ELEVENLABS_API_KEY        = os.getenv("ELEVENLABS_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MAGIC_HOUR_API_KEY        = os.getenv("MAGIC_HOUR_API_KEY", "") 
# ── Modelos LLM ───────────────────────────────────────────────────────────────
ANTHROPIC_MODEL = "claude-sonnet-4-5"
OPENAI_MODEL    = "gpt-4o"
GEMINI_MODEL    = "gemini-1.5-flash-8b"    # Gratis via Google AI Studio
GROQ_MODEL = "llama-3.3-70b-versatile"

# ── Parámetros del video ──────────────────────────────────────────────────────
VIDEO_TOTAL_SECONDS  = 10    # Duración objetivo del reel
SCENE_COUNT          = 3     # Cantidad de escenas
SCENE_DURATION_S     = 3     # Duración de cada escena en segundos (aprox.)
VIDEO_FORMAT         = "9:16"
VIDEO_WIDTH          = 1080
VIDEO_HEIGHT         = 1920
VIDEO_FPS            = 24

# ── TDAH Scene Bible — valores por defecto ────────────────────────────────────
TDAH_MAX_WORDS_ON_SCREEN    = 5
TDAH_MAX_VISUAL_ELEMENTS    = 3
TDAH_MIN_CONTRAST_RATIO     = 7.0
TDAH_REWARD_EVERY_N_SECONDS = 2
TDAH_COLOR_PALETTE          = ["#FF3B30", "#FFFFFF", "#1C1C1E"]
TDAH_FONT                   = "Inter Bold"
TDAH_FONT_SIZE_MIN          = 48
TDAH_MOTION_TYPE            = "purposeful_not_random"

# ── QA — umbrales mínimos de aprobación ──────────────────────────────────────
QA_MIN_SCORE_GLOBAL       = 0.75   # Score global mínimo para aprobar
QA_MIN_SCORE_COGNITIVE    = 0.80   # Score cognitivo mínimo (TDAH)
QA_MAX_WORDS_SCREEN       = TDAH_MAX_WORDS_ON_SCREEN
QA_MIN_CONTRAST           = TDAH_MIN_CONTRAST_RATIO
QA_MAX_VISUAL_ELEMENTS    = TDAH_MAX_VISUAL_ELEMENTS

# ── Verbose ───────────────────────────────────────────────────────────────────
VERBOSE = os.getenv("VERBOSE", "true").lower() == "true"
