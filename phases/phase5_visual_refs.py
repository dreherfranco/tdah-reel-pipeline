"""
FASE 5 — Generación de referencias visuales
Herramienta: Pollinations.AI (FLUX)
✅ 100% gratis | ✅ Sin registro | ✅ Sin API key | ✅ Sin tarjeta
Solo se necesita hacer un GET request a una URL.
"""
import json
import time
import requests
from urllib.parse import quote
from pathlib import Path
import config


def _generate_with_pollinations(prompt: str, output_path: Path, scene_id: int) -> bool:
    """
    Genera imagen con Pollinations.AI — sin registro, sin API key.
    Solo un GET request. Documentación: https://pollinations.ai
    """
    try:
        encoded = quote(prompt)
        url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width=576&height=1024"
            f"&model=flux"
            f"&seed={scene_id * 42}"
            f"&nologo=true"
        )
        if config.VERBOSE:
            print(f"  🌸 Llamando a Pollinations.AI (FLUX)...")

        resp = requests.get(url, timeout=90)

        if resp.status_code == 200 and len(resp.content) > 1000:
            output_path.write_bytes(resp.content)
            return True
        else:
            if config.VERBOSE:
                print(f"  ⚠️  Pollinations error {resp.status_code}")
            return False

    except Exception as e:
        if config.VERBOSE:
            print(f"  ⚠️  Error Pollinations: {e}")
        return False


def _generate_placeholder(scene_id: int, frase: str, output_path: Path):
    """Placeholder si Pollinations no está disponible."""
    try:
        from PIL import Image, ImageDraw
        colors_map = {1: (255, 45, 85), 2: (94, 23, 235), 3: (16, 185, 129)}
        bg = colors_map.get(scene_id, (28, 28, 30))
        img = Image.new("RGB", (576, 1024), color=(10, 10, 10))
        draw = ImageDraw.Draw(img)
        draw.ellipse([288-180, 400-180, 288+180, 400+180], fill=bg)
        draw.rectangle([40, 700, 536, 820], fill=(0, 0, 0))
        draw.text((288, 760), frase, fill="white", anchor="mm")
        draw.text((288, 100), f"ESCENA {scene_id}", fill=bg, anchor="mm")
        draw.text((288, 950), "[PLACEHOLDER]", fill=(100, 100, 100), anchor="mm")
        img.save(str(output_path))
    except ImportError:
        output_path.write_bytes(b"PLACEHOLDER")


def run(scene_bible: dict) -> dict:
    escenas = scene_bible.get("escenas", [])
    tdah    = scene_bible.get("tdah", {})
    visual  = scene_bible.get("visual", {})
    refs    = []

    for esc in escenas:
        scene_id    = esc.get("id", 1)
        frase       = esc.get("frase_pantalla", "")
        desc        = esc.get("descripcion_visual", "")
        restricciones = ", ".join(visual.get("restricciones_negativas", [
            "no text artifacts", "no clutter"
        ]))
        output_path = config.OUTPUT_DIR / f"ref_scene_{scene_id}.png"

        image_prompt = (
            f"Vertical 9:16 cinematic frame, high contrast. "
            f"{desc} "
            f"Clean background, maximum 3 visual elements, "
            f"main element occupies 40% of frame. "
            f"Negative: {restricciones}."
        )

        if config.VERBOSE:
            print(f"  🖼️  Generando referencia escena {scene_id}...")

        generated = _generate_with_pollinations(image_prompt, output_path, scene_id)

        if not generated:
            if config.VERBOSE:
                print(f"  📦 Usando placeholder para escena {scene_id}")
            _generate_placeholder(scene_id, frase, output_path)

        refs.append({
            "scene_id":   scene_id,
            "image_path": str(output_path),
            "prompt":     image_prompt,
            "frase":      frase,
            "generated":  generated,
            "provider":   "pollinations.ai/flux" if generated else "placeholder",
        })

        status = "✅ Pollinations" if generated else "📦 Mock"
        if config.VERBOSE:
            print(f"     {status} → {output_path.name}")

        # Pausa entre imágenes para no saturar la API
        if scene_id < len(escenas):
            time.sleep(15)

    result = {"references": refs, "total": len(refs)}
    output_file = config.OUTPUT_DIR / "phase5_refs.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        print(f"  ✅ {len(refs)} referencias en: {config.OUTPUT_DIR}")

    return result
