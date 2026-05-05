"""
FASE 6 — Generación del video con Magic Hour
SDK oficial de Python: pip install magic-hour
Clave en: magichour.ai/developer → Create API Key
✅ 400 créditos gratis al registrarse | ✅ Sin tarjeta | ✅ 100 créditos/día
"""
import json
import shutil
from pathlib import Path

from utils.ffmpeg_utils import trim_clip
import config


def _generate_with_magic_hour(prompt: str, image_path: str | None,
                               raw_path: Path, scene_id: int) -> bool:
    """Genera un clip con Magic Hour SDK."""
    if not config.MAGIC_HOUR_API_KEY:
        return False
    try:
        from magic_hour import Client
    except ImportError:
        if config.VERBOSE:
            print("  ⚠️  Instalar SDK: pip install magic-hour")
        return False

    try:
        client = Client(token=config.MAGIC_HOUR_API_KEY)

        if config.VERBOSE:
            print(f"  🪄 Enviando a Magic Hour...")

        if image_path and Path(image_path).exists():
            # image-to-video: usa la imagen de referencia de la Fase 5
            result = client.v1.image_to_video.generate(
                assets={"image_file_path": str(image_path)},
                end_seconds=5,
                model="ltx-2",
                resolution="480p",
                name=f"TDAH_scene_{scene_id}",
                style={"prompt": prompt},
                wait_for_completion=True,
                download_outputs=True,
                download_directory=str(config.OUTPUT_DIR),
            )
        else:
            # text-to-video: sin imagen de referencia
            result = client.v1.text_to_video.generate(
                end_seconds=5,
                model="ltx-2",
                resolution="480p",
                name=f"TDAH_scene_{scene_id}",
                style={
                    "prompt": prompt,
                    "aspect_ratio": "9:16",
                },
                wait_for_completion=True,
                download_outputs=True,
                download_directory=str(config.OUTPUT_DIR),
            )

        # Mover el archivo descargado a raw_path
        if result.downloaded_paths:
            downloaded = Path(result.downloaded_paths[0])
            if downloaded.exists():
                shutil.move(str(downloaded), str(raw_path))
                if config.VERBOSE:
                    print(f"  ✅ Créditos usados: {result.credits_charged}")
                return True

        if config.VERBOSE:
            print(f"  ⚠️  Magic Hour no devolvió archivo. Status: {result.status}")
        return False

    except Exception as e:
        if config.VERBOSE:
            print(f"  ⚠️  Error Magic Hour: {e}")
        return False


def _create_mock_clip(output_path: Path, scene_id: int):
    """Genera un clip de color sólido con FFmpeg como placeholder."""
    import subprocess
    colors = ["#1C1C1E", "#FF3B30", "#10B981"]
    color = colors[(scene_id - 1) % len(colors)]
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"color=c={color}:size=1080x1920:rate=24",
        "-t", str(config.SCENE_DURATION_S + 1),
        "-c:v", "libx264",
        "-loglevel", "error",
        str(output_path),
    ]
    try:
        subprocess.run(cmd, check=True)
    except Exception:
        output_path.write_bytes(b"")


def run(scene_bible: dict, refs_data: dict) -> dict:
    escenas = scene_bible.get("escenas", [])
    refs_by_id = {r["scene_id"]: r["image_path"]
                  for r in refs_data.get("references", [])}

    use_mh = bool(config.MAGIC_HOUR_API_KEY)
    clips  = []

    for esc in escenas:
        scene_id     = esc.get("id", 1)
        prompt_en    = esc.get("prompt_tecnico_en", "")
        image_ref    = refs_by_id.get(scene_id)
        raw_path     = config.OUTPUT_DIR / f"raw_scene_{scene_id}.mp4"
        trimmed_path = config.OUTPUT_DIR / f"clip_scene_{scene_id}.mp4"

        if config.VERBOSE:
            print(f"  🎬 Generando escena {scene_id}...")

        generated = False
        if use_mh:
            generated = _generate_with_magic_hour(
                prompt_en, image_ref, raw_path, scene_id
            )

        if not generated:
            if config.VERBOSE:
                print(f"  📦 Usando clip mock para escena {scene_id}")
            _create_mock_clip(raw_path, scene_id)

        # Recortar con FFmpeg
        try:
            trim_clip(raw_path, trimmed_path,
                      start=0.2, duration=config.SCENE_DURATION_S)
            trimmed_ok = True
        except Exception as e:
            if config.VERBOSE:
                print(f"  ⚠️  FFmpeg no disponible: {e}")
            shutil.copy(raw_path, trimmed_path)
            trimmed_ok = False

        clips.append({
            "scene_id":      scene_id,
            "raw_path":      str(raw_path),
            "trimmed_path":  str(trimmed_path),
            "duration_s":    config.SCENE_DURATION_S,
            "generated_api": generated,
            "trimmed_ok":    trimmed_ok,
            "provider":      "magic_hour/ltx-2" if generated else "mock",
        })

        status = "✅ Magic Hour" if generated else "📦 Mock"
        if config.VERBOSE:
            print(f"     {status} → {trimmed_path.name}")

    result = {"clips": clips, "total": len(clips)}
    output_file = config.OUTPUT_DIR / "phase6_clips.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        print(f"  ✅ {len(clips)} clips listos. Metadata en: {output_file}")

    return result
