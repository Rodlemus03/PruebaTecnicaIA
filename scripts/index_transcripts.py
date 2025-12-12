import argparse

from src.transcript_repository import (
    get_unindexed_transcripts,
    load_transcript_json,
    mark_transcript_indexed,
    get_transcript_by_id,
)
from src.vector_index import add_transcript_to_index


def parse_args():
    parser = argparse.ArgumentParser(
        description="Indexa transcripciones en el índice vectorial (FAISS)."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--id",
        type=int,
        help="ID de una transcripción específica a indexar.",
    )
    group.add_argument(
        "--all",
        action="store_true",
        help="Indexar todas las transcripciones no indexadas.",
    )
    return parser.parse_args()


def index_transcript(transcript_id: int) -> None:
    record = get_transcript_by_id(transcript_id)
    if record is None:
        print(f"[WARN] No se encontró transcripción con id={transcript_id}")
        return

    transcript_data = load_transcript_json(record["transcript_path"])
    segments = transcript_data.get("segments", [])

    if not segments:
        print(f"[WARN] Transcripción {transcript_id} no tiene segmentos; se omite.")
        return

    print(f"[INFO] Indexando transcripción {transcript_id} ({len(segments)} segmentos) ...")
    count = add_transcript_to_index(transcript_id, segments)

    mark_transcript_indexed(transcript_id)
    print(f"[OK] Transcripción {transcript_id} indexada. Segmentos añadidos: {count}")


def main() -> None:
    args = parse_args()

    if args.id:
        index_transcript(args.id)
        return

    if args.all:
        pending = get_unindexed_transcripts()
        if not pending:
            print("[INFO] No hay transcripciones pendientes de indexar.")
            return

        for item in pending:
            index_transcript(item["id"])
        return

    print("[ERROR] Debes indicar --id <n> o --all")


if __name__ == "__main__":
    main()
