"""
main.py — Orquestador principal del pipeline TDAH-First Reel.

Ejecuta las 8 fases en secuencia, pasando el output de cada fase
como input de la siguiente. Permite ejecutar el pipeline completo
o una fase específica con --phase.

Uso:
    python main.py --pdf ruta/al/documento.pdf
    python main.py --pdf ruta/al/documento.pdf --phase 2
    python main.py --pdf ruta/al/documento.pdf --verbose
"""
import sys
import json
import argparse
import time
from pathlib import Path

# Verificar Python mínimo
if sys.version_info < (3, 10):
    print("❌ Se requiere Python 3.10 o superior.")
    sys.exit(1)

import config

# Importar fases
from phases import (
    phase1_extraction,
    phase2_hook_injector,
    phase3_psych_mapping,
    phase4_scene_bible,
    phase5_visual_refs,
    phase6_video,
    phase7_audio,
    phase8_qa,
)

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import track
    console = Console()
    USE_RICH = True
except ImportError:
    USE_RICH = False


# ── Helpers de presentación ───────────────────────────────────────────────────

def print_header():
    header = """
╔══════════════════════════════════════════════════════════╗
║           🧠  TDAH-First Reel Pipeline  🎬              ║
║   TP Interfaz Hombre-Máquina — IHM 2026                 ║
╚══════════════════════════════════════════════════════════╝
    """
    print(header)


def print_phase(num: int, name: str):
    bar = "─" * 54
    print(f"\n┌{bar}┐")
    print(f"│  FASE {num}  {name:<46}│")
    print(f"└{bar}┘")


def print_done(elapsed: float):
    print(f"\n{'═' * 56}")
    print(f"  ✅ Pipeline completado en {elapsed:.1f}s")
    print(f"  📁 Outputs en: {config.OUTPUT_DIR.resolve()}")
    print(f"{'═' * 56}\n")


def load_json(path: Path) -> dict | None:
    """Carga un JSON guardado por una fase anterior."""
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return None


# ── Ejecución de cada fase ────────────────────────────────────────────────────

def run_phase(phase_num: int, pdf_path: Path):
    """Ejecuta la fase indicada, cargando outputs anteriores si existen."""

    # Rutas de outputs intermedios
    f1 = config.OUTPUT_DIR / "phase1_extraction.json"
    f2 = config.OUTPUT_DIR / "phase2_hook.json"
    f3 = config.OUTPUT_DIR / "phase3_psych_mapping.json"
    f4 = config.OUTPUT_DIR / "phase4_scene_bible.json"
    f5 = config.OUTPUT_DIR / "phase5_refs.json"
    f6 = config.OUTPUT_DIR / "phase6_clips.json"
    f7 = config.OUTPUT_DIR / "phase7_audio.json"

    if phase_num == 1:
        print_phase(1, "Extracción del PDF conceptual")
        return phase1_extraction.run(pdf_path)

    elif phase_num == 2:
        print_phase(2, "Attention Hook Injector")
        extraction = load_json(f1) or phase1_extraction.run(pdf_path)
        return phase2_hook_injector.run(extraction)

    elif phase_num == 3:
        print_phase(3, "Traducción psicológica (IHM)")
        extraction = load_json(f1) or phase1_extraction.run(pdf_path)
        hook_data  = load_json(f2) or phase2_hook_injector.run(extraction)
        return phase3_psych_mapping.run(extraction, hook_data)

    elif phase_num == 4:
        print_phase(4, "TDAH Scene Bible")
        extraction = load_json(f1) or phase1_extraction.run(pdf_path)
        hook_data  = load_json(f2) or phase2_hook_injector.run(extraction)
        return phase4_scene_bible.run(extraction, hook_data)

    elif phase_num == 5:
        print_phase(5, "Referencias visuales")
        extraction  = load_json(f1) or phase1_extraction.run(pdf_path)
        hook_data   = load_json(f2) or phase2_hook_injector.run(extraction)
        scene_bible = load_json(f4) or phase4_scene_bible.run(extraction, hook_data)
        return phase5_visual_refs.run(scene_bible)

    elif phase_num == 6:
        print_phase(6, "Generación del video (Veo / Runway)")
        extraction  = load_json(f1) or phase1_extraction.run(pdf_path)
        hook_data   = load_json(f2) or phase2_hook_injector.run(extraction)
        scene_bible = load_json(f4) or phase4_scene_bible.run(extraction, hook_data)
        refs_data   = load_json(f5) or phase5_visual_refs.run(scene_bible)
        return phase6_video.run(scene_bible, refs_data)

    elif phase_num == 7:
        print_phase(7, "Voz y audio (TTS)")
        extraction  = load_json(f1) or phase1_extraction.run(pdf_path)
        hook_data   = load_json(f2) or phase2_hook_injector.run(extraction)
        scene_bible = load_json(f4) or phase4_scene_bible.run(extraction, hook_data)
        return phase7_audio.run(hook_data, scene_bible)

    elif phase_num == 8:
        print_phase(8, "Cognitive Load QA")
        extraction  = load_json(f1) or phase1_extraction.run(pdf_path)
        hook_data   = load_json(f2) or phase2_hook_injector.run(extraction)
        scene_bible = load_json(f4) or phase4_scene_bible.run(extraction, hook_data)
        clips_data  = load_json(f6) or {}
        return phase8_qa.run(scene_bible, clips_data, hook_data)

    else:
        print(f"❌ Fase {phase_num} no reconocida. Usar 1–8.")
        sys.exit(1)


def run_full_pipeline(pdf_path: Path):
    """Ejecuta las 8 fases en secuencia."""
    start = time.time()
    print_header()
    print(f"  📄 PDF: {pdf_path.name}")
    print(f"  🤖 LLM: {config.LLM_PROVIDER} | Video: {config.VIDEO_PROVIDER} | TTS: {config.TTS_PROVIDER}")

    # Fase 1
    print_phase(1, "Extracción del PDF conceptual")
    extraction = phase1_extraction.run(pdf_path)

    # Fase 2
    print_phase(2, "Attention Hook Injector")
    hook_data = phase2_hook_injector.run(extraction)

    # Fase 3
    print_phase(3, "Traducción psicológica (IHM)")
    psych_map = phase3_psych_mapping.run(extraction, hook_data)

    # Fase 4
    print_phase(4, "TDAH Scene Bible")
    scene_bible = phase4_scene_bible.run(extraction, hook_data)

    # Fase 5
    print_phase(5, "Referencias visuales")
    refs_data = phase5_visual_refs.run(scene_bible)

    # Fase 6
    print_phase(6, "Generación del video (Veo / Runway)")
    clips_data = phase6_video.run(scene_bible, refs_data)

    # Fase 7
    print_phase(7, "Voz y audio (TTS)")
    audio_data = phase7_audio.run(hook_data, scene_bible)

    # Fase 8
    print_phase(8, "Cognitive Load QA")
    qa_report = phase8_qa.run(scene_bible, clips_data, hook_data)

    # Resumen final
    elapsed = time.time() - start
    print_done(elapsed)

    # Componer reel si el QA aprueba
    if qa_report.get("reel_aprobado"):
        _compose_final_reel(clips_data, audio_data)
    else:
        regen = qa_report.get("escenas_para_regenerar", [])
        print(f"⚠️  Reel pendiente. Escenas para regenerar: {regen}")
        print(f"   Ejecutá: python main.py --pdf {pdf_path} --phase 6")

    return qa_report


def _compose_final_reel(clips_data: dict, audio_data: dict):
    """Concatena los clips aprobados y agrega el audio de locución."""
    from utils.ffmpeg_utils import concat_clips, add_audio, normalize_format

    clip_paths = [c["trimmed_path"] for c in clips_data.get("clips", [])]
    final_raw  = config.OUTPUT_DIR / "final_reel_raw.mp4"
    final_out  = config.OUTPUT_DIR / "final_reel.mp4"

    print(f"\n  🎬 Componiendo reel final ({len(clip_paths)} clips)...")

    try:
        concat_clips(clip_paths, final_raw)

        full_audio = audio_data.get("full_audio_path")
        voice_delay = audio_data.get("voice_delay_s", 0.5)

        if full_audio and Path(full_audio).exists():
            add_audio(final_raw, full_audio, final_out, audio_delay=voice_delay)
        else:
            normalize_format(final_raw, final_out)

        print(f"  🎉 Reel final listo: {final_out.resolve()}")

    except Exception as e:
        print(f"  ⚠️  Error componiendo reel (FFmpeg no disponible): {e}")
        print(f"  📁 Los clips individuales están en: {config.OUTPUT_DIR}")


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="TDAH-First Reel Pipeline — TP Interfaz Hombre-Máquina"
    )
    parser.add_argument(
        "--pdf", required=True, type=Path,
        help="Ruta al PDF conceptual fuente."
    )
    parser.add_argument(
        "--phase", type=int, default=0,
        help="Ejecutar solo una fase (1-8). Sin este flag: pipeline completo."
    )
    parser.add_argument(
        "--verbose", action="store_true",
        help="Activar salida detallada (override de config.py)."
    )

    args = parser.parse_args()

    if args.verbose:
        config.VERBOSE = True

    if not args.pdf.exists():
        print(f"❌ No se encontró el PDF: {args.pdf}")
        sys.exit(1)

    if args.phase:
        # Ejecutar solo la fase indicada
        print_header()
        result = run_phase(args.phase, args.pdf)
        print(f"\n  ✅ Fase {args.phase} completada.")
        print(f"  📁 Output en: {config.OUTPUT_DIR.resolve()}")
    else:
        # Pipeline completo
        run_full_pipeline(args.pdf)


if __name__ == "__main__":
    main()
