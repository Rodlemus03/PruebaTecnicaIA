from pathlib import Path
import subprocess
from datetime import datetime
from typing import Optional

from .asr_service import setup_ffmpeg  # reutilizamos la config


BASE_DIR = Path(__file__).resolve().parent.parent
AUDIO_DIR = BASE_DIR / "data" / "audio"


def capture_radio_stream(
    stream_url: str,
    duration_seconds: int = 30,
    output_dir: Optional[Path] = None,
) -> Path:
    """
    Captura audio desde un stream de radio online usando ffmpeg.

    :param duration_seconds: duración en segundos a grabar
    :param output_dir: carpeta donde guardar el mp3
    :return: ruta del archivo de audio generado
    """
    setup_ffmpeg()

    if output_dir is None:
        output_dir = AUDIO_DIR

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    filename = f"radio_chunk_{timestamp}.mp3"
    output_path = output_dir / filename

    cmd = [
        "ffmpeg",
        "-y",                
        "-i", stream_url,    
        "-t", str(duration_seconds),
        "-vn",               
        "-acodec", "mp3",
        str(output_path),
    ]

    print(f"[INFO] Capturando {duration_seconds}s de audio desde: {stream_url}")
    print(f"[INFO] Guardando en: {output_path}")

    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Error al capturar el stream de radio: {e}")

    return output_path
