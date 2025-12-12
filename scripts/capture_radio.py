import argparse
from pathlib import Path

from src.stream_capture import capture_radio_stream


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Captura audio desde una radio online usando ffmpeg."
    )
    parser.add_argument(
        "--url",
        required=True,
        help="URL del stream de radio.",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=30,
        help="Duración de la captura en segundos (por defecto 30).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Directorio de salida para el archivo de audio (opcional).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = Path(args.output_dir) if args.output_dir else None

    audio_path = capture_radio_stream(
        stream_url=args.url,
        duration_seconds=args.duration,
        output_dir=output_dir,
    )

    print(f"[OK] Audio capturado en: {audio_path}")


if __name__ == "__main__":
    main()
