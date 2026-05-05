"""
utils/ffmpeg_utils.py — Operaciones de postproducción con FFmpeg.

Funciones:
  - trim_clip: recorta un clip a la duración exacta deseada.
  - concat_clips: une múltiples clips en un reel final.
  - add_audio: mezcla un MP3 de locución sobre el video.
  - add_text_overlay: agrega texto en pantalla (subtítulos).
  - normalize_format: asegura 9:16, 1080x1920, 24fps, MP4.

Requiere FFmpeg instalado en el sistema:
  Ubuntu/Debian: sudo apt install ffmpeg
  macOS:         brew install ffmpeg
  Windows:       https://ffmpeg.org/download.html
"""
import subprocess
import shutil
from pathlib import Path


def _check_ffmpeg():
    """Verifica que FFmpeg esté disponible en el sistema."""
    if not shutil.which("ffmpeg"):
        raise EnvironmentError(
            "FFmpeg no está instalado o no está en el PATH.\n"
            "Ubuntu: sudo apt install ffmpeg\n"
            "macOS:  brew install ffmpeg"
        )


def trim_clip(input_path: str | Path, output_path: str | Path,
              start: float = 0.2, duration: float = 3.0) -> Path:
    """
    Recorta un clip de video a la duración indicada.

    El offset start=0.2 evita el primer frame (suele tener artefactos
    en clips generados por Veo/Runway).

    Args:
        input_path:  Ruta al clip crudo.
        output_path: Ruta de salida del clip recortado.
        start:       Segundo desde donde empezar el recorte.
        duration:    Duración del clip recortado en segundos.

    Returns:
        Path del clip recortado.
    """
    _check_ffmpeg()
    cmd = [
        "ffmpeg", "-y",
        "-i", str(input_path),
        "-ss", str(start),
        "-t",  str(duration),
        "-vf", f"fps={24},scale={1080}:{1920}:force_original_aspect_ratio=decrease,"
               f"pad={1080}:{1920}:(ow-iw)/2:(oh-ih)/2",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "18",
        "-c:a", "aac",
        "-loglevel", "error",
        str(output_path),
    ]
    subprocess.run(cmd, check=True)
    return Path(output_path)


def concat_clips(clip_paths: list[str | Path], output_path: str | Path) -> Path:
    """
    Une una lista de clips en orden en un único video MP4.

    Usa el demuxer concat de FFmpeg (más rápido que el filtro concat
    para clips del mismo formato).

    Args:
        clip_paths:  Lista de rutas a los clips recortados y aprobados.
        output_path: Ruta del reel final.

    Returns:
        Path del reel final.
    """
    _check_ffmpeg()

    # Crear archivo de lista temporal
    list_file = Path(output_path).parent / "_concat_list.txt"
    with open(list_file, "w") as f:
        for p in clip_paths:
            f.write(f"file '{Path(p).resolve()}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(list_file),
        "-c:v", "libx264",
        "-c:a", "aac",
        "-loglevel", "error",
        str(output_path),
    ]
    subprocess.run(cmd, check=True)
    list_file.unlink(missing_ok=True)
    return Path(output_path)


def add_audio(video_path: str | Path, audio_path: str | Path,
              output_path: str | Path, audio_delay: float = 0.5) -> Path:
    """
    Mezcla audio de locución sobre el video.

    El parámetro audio_delay=0.5s asegura que la voz empiece
    medio segundo después de aparecer el texto (principio TDAH:
    evitar que ambos canales compitan en el mismo instante).

    Args:
        video_path:  Video sin audio o con audio de fondo.
        audio_path:  Archivo de locución MP3/WAV.
        output_path: Video final con audio mezclado.
        audio_delay: Segundos de retraso de la voz respecto al video.

    Returns:
        Path del video con audio.
    """
    _check_ffmpeg()
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-i", str(audio_path),
        "-filter_complex",
        f"[1:a]adelay={int(audio_delay * 1000)}|{int(audio_delay * 1000)}[delayed_audio];"
        f"[0:a][delayed_audio]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v",
        "-map", "[aout]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-loglevel", "error",
        str(output_path),
    ]
    subprocess.run(cmd, check=True)
    return Path(output_path)


def normalize_format(input_path: str | Path, output_path: str | Path) -> Path:
    """
    Normaliza el video al formato final del reel: 9:16, 1080x1920, 24fps, MP4.

    Se ejecuta como último paso antes de entregar el reel.

    Args:
        input_path:  Video a normalizar.
        output_path: Video normalizado listo para publicar.

    Returns:
        Path del video normalizado.
    """
    _check_ffmpeg()
    cmd = [
        "ffmpeg", "-y",
        "-i", str(input_path),
        "-vf", "fps=24,scale=1080:1920:force_original_aspect_ratio=decrease,"
               "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
        "-c:v", "libx264",
        "-profile:v", "high",
        "-level", "4.0",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-movflags", "+faststart",
        "-loglevel", "error",
        str(output_path),
    ]
    subprocess.run(cmd, check=True)
    return Path(output_path)
