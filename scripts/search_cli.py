import argparse

from src.search_engine import keyword_search, semantic_search


def parse_args():
    parser = argparse.ArgumentParser(
        description="Buscar en las transcripciones (keyword o semántico)."
    )
    parser.add_argument(
        "--query",
        "-q",
        required=True,
        help="Consulta a buscar.",
    )
    parser.add_argument(
        "--mode",
        "-m",
        choices=["keyword", "semantic"],
        default="keyword",
        help="Tipo de búsqueda: 'keyword' o 'semantic'.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Número máximo de resultados (para modo semantic).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    print(f"[INFO] Modo de búsqueda: {args.mode}")
    print(f"[INFO] Consulta: {args.query}")

    if args.mode == "keyword":
        results = keyword_search(args.query, limit=args.top_k)
        if not results:
            print("[INFO] Sin resultados.")
            return

        for r in results:
            print("=" * 80)
            print(f"Transcription ID  : {r['transcript_id']}")
            print(f"Fuente            : {r['source_type']} ({r['source_id']})")
            if r.get("radio_url"):
                print(f"Radio URL         : {r['radio_url']}")
            print(f"Fecha             : {r['created_at']}")
            print(f"Idioma            : {r['language']}")
            print(f"Snippet           : {r['snippet']}")
            print("=" * 80)
    else:
        results = semantic_search(args.query, top_k=args.top_k)
        if not results:
            print("[INFO] Sin resultados (o índice vectorial vacío).")
            return

        for r in results:
            print("=" * 80)
            print(f"Transcription ID  : {r['transcript_id']}")
            print(f"Segment index     : {r['segment_index']}")
            print(f"Start-End (s)     : {r['start']} - {r['end']}")
            print(f"Score             : {r['score']:.4f}")
            print(f"Texto             : {r['text']}")
            print("=" * 80)


if __name__ == "__main__":
    main()
