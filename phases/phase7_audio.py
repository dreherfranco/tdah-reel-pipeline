"""
═══════════════════════════════════════════════════════════════
FASE 7 — Voz y audio
═══════════════════════════════════════════════════════════════

Objetivo:
  Generar la locución del video a partir de las frases de cada
  escena, usando Text-to-Speech de alta calidad.

  REGLA FUNDAMENTAL: la voz NO compite con el texto en pantalla.
  El audio empieza 0.5 segundos después de que aparece el texto,
  respetando el procesamiento serial (no paralelo) del canal
  auditivo-visual en la memoria de trabajo.

Herramientas:
  - Azure Speech TTS HD Voices (proveedor principal)
  - ElevenLabs API              (alternativa)
  - gTTS (Google TTS gratuito)  (fallback sin clave)

Justificación IHM:
  MEMORIA DE TRABAJO — la memoria de trabajo tiene capacidad
  limitada (~7±2 chunks). Recibir texto visual y voz simultáneos
  en el mismo instante satura ambos canales (efecto de atención
  dividida). El delay de 0.5s permite que el sistema visual
  procese el texto antes de activar el canal auditivo.

  REDUCCIÓN DE FRICCIÓN — una voz robótica o plana reduce la
  credibilidad del mensaje. Las voces HD de Azure/ElevenLabs
  mantienen naturalidad expresiva que refuerza la emoción.

Salida:
  - output/audio_scene_1.mp3
  - output/audio_scene_2.mp3
  - output/audio_scene_3.mp3
  - output/audio_full.mp3  (locución completa concatenada)
  - phase7_audio.json
═══════════════════════════════════════════════════════════════
"""
import json
import subprocess
import shutil
from pathlib import Path

import config


def _tts_azure(text: str, output_path: Path) -> bool:
    """Genera audio con Azure Speech TTS HD."""
    if not config.AZURE_SPEECH_KEY:
        return False
    try:
        import azure.cognitiveservices.speech as speechsdk

        speech_config = speechsdk.SpeechConfig(
            subscription=config.AZURE_SPEECH_KEY,
            region=config.AZURE_SPEECH_REGION,
        )
        # Voz HD en español neutro, expresiva y natural
        speech_config.speech_synthesis_voice_name = "es-MX-JorgeNeural"
        speech_config.set_speech_synthesis_output_format(
            speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
        )

        synthesizer = speechsdk.SpeechSynthesizer(
            speech_config=speech_config,
            audio_config=speechsdk.audio.AudioOutputConfig(filename=str(output_path))
        )
        result = synthesizer.speak_text_async(text).get()
        return result.reason.name == "SynthesizingAudioCompleted"
    except Exception as e:
        if config.VERBOSE:
            print(f"  ⚠️  Azure TTS error: {e}")
        return False


def _tts_elevenlabs(text: str, output_path: Path) -> bool:
    """Genera audio con ElevenLabs API."""
    if not config.ELEVENLABS_API_KEY:
        return False
    try:
        import requests
        voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel — voz empática y clara
        headers  = {"xi-api-key": config.ELEVENLABS_API_KEY, "Content-Type": "application/json"}
        payload  = {
            "text": text,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.6, "similarity_boost": 0.8},
        }
        resp = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
            headers=headers, json=payload, timeout=30
        )
        if resp.status_code == 200:
            output_path.write_bytes(resp.content)
            return True
    except Exception as e:
        if config.VERBOSE:
            print(f"  ⚠️  ElevenLabs error: {e}")
    return False


def _tts_gtts(text: str, output_path: Path) -> bool:
    """Genera audio con gTTS (gratuito, sin clave). Fallback."""
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang="es", slow=False)
        tts.save(str(output_path))
        return True
    except Exception as e:
        if config.VERBOSE:
            print(f"  ⚠️  gTTS error: {e}")
        return False


def _generate_silence(duration_s: float, output_path: Path) -> bool:
    """Genera un archivo de silencio con FFmpeg como último fallback."""
    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"anullsrc=r=16000:cl=mono",
            "-t", str(duration_s),
            "-loglevel", "error",
            str(output_path),
        ]
        subprocess.run(cmd, check=True)
        return True
    except Exception:
        return False


def _concat_audio(audio_paths: list[Path], output_path: Path) -> bool:
    """Concatena múltiples archivos de audio en uno solo con FFmpeg."""
    list_file = config.OUTPUT_DIR / "_audio_list.txt"
    with open(list_file, "w") as f:
        for p in audio_paths:
            f.write(f"file '{p.resolve()}'\n")
    try:
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(list_file),
            "-c:a", "libmp3lame",
            "-q:a", "2",
            "-loglevel", "error",
            str(output_path),
        ]
        subprocess.run(cmd, check=True)
        list_file.unlink(missing_ok=True)
        return True
    except Exception:
        list_file.unlink(missing_ok=True)
        return False


def run(hook_data: dict, scene_bible: dict) -> dict:
    """
    Ejecuta la Fase 7: genera locución por escena y concatena el audio completo.

    Args:
        hook_data:   Resultado Fase 2 (frases por escena).
        scene_bible: Resultado Fase 4 (delay configurado en tdah params).

    Returns:
        Diccionario con rutas a los archivos de audio generados.
    """
    frases = hook_data.get("frases_por_escena", {})
    escenas_frases = [
        frases.get("escena_1", ""),
        frases.get("escena_2", ""),
        frases.get("escena_3", ""),
    ]

    provider = config.TTS_PROVIDER.lower()
    audio_files = []
    results = []

    for i, frase in enumerate(escenas_frases, start=1):
        output_path = config.OUTPUT_DIR / f"audio_scene_{i}.mp3"

        if config.VERBOSE:
            print(f"  🎙️  Generando voz escena {i}: \"{frase}\"")

        generated = False

        if provider == "azure":
            generated = _tts_azure(frase, output_path)
        elif provider == "elevenlabs":
            generated = _tts_elevenlabs(frase, output_path)

        # Fallback: gTTS
        if not generated:
            if config.VERBOSE:
                print(f"  🔄 Fallback gTTS para escena {i}...")
            generated = _tts_gtts(frase, output_path)

        # Último fallback: silencio
        if not generated:
            if config.VERBOSE:
                print(f"  🔇 Generando silencio para escena {i}...")
            generated = _generate_silence(config.SCENE_DURATION_S, output_path)

        audio_files.append(output_path)
        results.append({
            "scene_id":   i,
            "frase":      frase,
            "audio_path": str(output_path),
            "provider":   provider if generated else "silence",
            "generated":  generated,
        })

        if config.VERBOSE:
            status = "✅" if generated else "🔇"
            print(f"     {status} → {output_path.name}")

    # Concatenar todo el audio
    full_audio_path = config.OUTPUT_DIR / "audio_full.mp3"
    concat_ok = _concat_audio(audio_files, full_audio_path)

    if config.VERBOSE:
        if concat_ok:
            print(f"  🎵 Audio completo: {full_audio_path.name}")
        else:
            print(f"  ⚠️  No se pudo concatenar audio (FFmpeg no disponible)")

    result = {
        "scenes":          results,
        "full_audio_path": str(full_audio_path) if concat_ok else None,
        "voice_delay_s":   scene_bible.get("tdah", {}).get("audio_voice_delay_seconds", 0.5),
        "total":           len(results),
    }

    output_file = config.OUTPUT_DIR / "phase7_audio.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    if config.VERBOSE:
        print(f"  ✅ Audio guardado. Metadata en: {output_file}")

    return result
