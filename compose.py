"""
compose.py — Compone el reel final usando los clips ya generados.
Usar cuando las fases 1-8 ya corrieron y solo falta unir todo.
"""
import json
from pathlib import Path
import config

def main():
    # Cargar outputs ya generados
    clips_file = config.OUTPUT_DIR / "phase6_clips.json"
    audio_file = config.OUTPUT_DIR / "phase7_audio.json"

    if not clips_file.exists():
        print("❌ No existe phase6_clips.json — corré la fase 6 primero")
        return

    with open(clips_file) as f:
        clips_data = json.load(f)
    with open(audio_file) as f:
        audio_data = json.load(f)

    clip_paths = [c["trimmed_path"] for c in clips_data.get("clips", [])]

    print(f"  🎬 Componiendo reel con {len(clip_paths)} clips...")

    from utils.ffmpeg_utils import concat_clips, normalize_format

    final_raw = config.OUTPUT_DIR / "final_reel_raw.mp4"
    final_out = config.OUTPUT_DIR / "final_reel.mp4"

    # Unir clips
    concat_clips(clip_paths, final_raw)
    print(f"  ✅ Clips unidos: {final_raw.name}")

    # Agregar audio
    full_audio = audio_data.get("full_audio_path")
    voice_delay = audio_data.get("voice_delay_s", 0.5)

    # Agregar audio directamente (el video no tiene pista de audio)
    if full_audio and Path(full_audio).exists():
        import subprocess
        cmd = [
            "ffmpeg", "-y",
            "-i", str(final_raw),
            "-i", str(full_audio),
            "-map", "0:v",
            "-map", "1:a",
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            "-loglevel", "error",
            str(final_out),
        ]
        subprocess.run(cmd, check=True)
        print(f"  ✅ Audio agregado: {final_out.name}")
    else:
        normalize_format(final_raw, final_out)
        print(f"  ✅ Video normalizado: {final_out.name}")

    print(f"\n  🎉 Reel final listo: {final_out.resolve()}")

if __name__ == "__main__":
    main()