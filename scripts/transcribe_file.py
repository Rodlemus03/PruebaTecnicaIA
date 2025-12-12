import argparse
from pathlib import Path
from datetime import datetime, timezone

from src.asr_service import transcribe_audio
from src.transcript_repository import (
    save_transcript_json,
    get_transcript_text,
    insert_transcript_record,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transcribe un archivo de audio y guarda la transcripción en JSON + SQLite."
    )
    parser.add_argument(
        "audio_path",
        type=str,
        help="Ruta al archivo de audio (mp3, wav, etc.).",
    )
    parser.add_argument(
        "--language",
        "-l",
        type=str,
        default="es",
        help="Idioma del audio (por defecto 'es').",
    )
    parser.add_argument(
        "--source-type",
        type=str,
        default="file",
        choices=["file", "radio"],
        help="Tipo de fuente: 'file' o 'radio'.",
    )
    parser.add_argument(
        "--radio-url",
        type=str,
        default=None,
        help="URL de la radio (si aplica).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    audio_path = Path(args.audio_path)
    if not audio_path.exists():
        raise SystemExit(f"[ERROR] No se encontró el archivo de audio: {audio_path}")

    audio_path_resolved = audio_path.resolve()
    base_name = audio_path_resolved.stem

    # carpeta de transcripts
    transcripts_dir = Path("data") / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    transcript_path = transcripts_dir / f"{base_name}.json"

    print(f"[INFO] Transcribiendo: {audio_path_resolved}")
    transcript = transcribe_audio(str(audio_path_resolved), language=args.language)

    # Guardar JSON
    save_transcript_json(transcript, str(transcript_path))

    # Texto completo
    full_text = get_transcript_text(transcript)

    # Registro en BD
    created_at = datetime.now(timezone.utc).isoformat()
    transcript_id = insert_transcript_record(
        source_type=args.source_type,
        source_id=base_name,
        audio_path=str(audio_path_resolved),
        transcript_path=str(transcript_path.resolve()),
        radio_url=args.radio_url,
        created_at=created_at,
        language=args.language,
        text=full_text,
    )

    print(f"[OK] Transcripción guardada en: {transcript_path}")
    print(f"[OK] Registro creado en BD con id: {transcript_id}")


if __name__ == "__main__":
    main()
