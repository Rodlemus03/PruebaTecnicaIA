from pathlib import Path
import os
import shutil

import whisper

# ====== CONFIGURACIÓN FFMPEG LOCAL ======

BASE_DIR = Path(__file__).resolve().parent.parent
FFMPEG_DIR = BASE_DIR / "ffmpeg"


def setup_ffmpeg() -> None:
    """
    Se asegura de que ffmpeg esté disponible en PATH.
    Usa el ffmpeg.exe local si existe.
    """
    if shutil.which("ffmpeg"):
        return

    local_ffmpeg = FFMPEG_DIR / "ffmpeg.exe"
    if local_ffmpeg.exists():
        os.environ["PATH"] = str(FFMPEG_DIR) + os.pathsep + os.environ.get("PATH", "")
        return

    print(
        "[WARN] No se encontró ffmpeg en PATH ni en 'ffmpeg/'. "
        "Incluye ffmpeg.exe en la carpeta ffmpeg o instálalo en el sistema."
    )


setup_ffmpeg()

# ====== MODELO WHISPER LOCAL ======

MODEL = whisper.load_model("tiny")


def transcribe_audio(audio_path: str, language: str = "es") -> dict:
    """
    Transcribe un archivo de audio usando Whisper local.
    Devuelve un dict con:
        - text: texto completo
        - segments: lista de segmentos (start, end, text, etc.)
        - language: idioma
    """
    path = Path(audio_path).resolve().as_posix()
    print(f"[INFO] Transcribiendo audio localmente: {path}")

    result = MODEL.transcribe(
        path,
        language=language,
        fp16=False,  # para CPU
    )

    return {
        "text": result.get("text", ""),
        "segments": result.get("segments", []),
        "language": language,
    }
