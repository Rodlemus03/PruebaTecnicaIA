from datetime import datetime, timezone
from pathlib import Path

from src.stream_capture import capture_radio_stream
from src.asr_service import transcribe_audio
from src.transcript_repository import (
    init_db,
    save_transcript_json,
    get_transcript_text,
    insert_transcript_record,
    get_unindexed_transcripts,
    get_transcript_by_id,
    load_transcript_json,
    mark_transcript_indexed,
)
from src.vector_index import add_transcript_to_index
from src.search_engine import keyword_search, semantic_search


# ==========================
#   OPCIONES DEL MENÚ
# ==========================

def opcion_1_capturar_y_transcribir():
    print("\n=== 1) Capturar audio de radio y transcribir ===")
    radio_name = input("Nombre de la radio (etiqueta que verás en los resultados): ").strip()
    if not radio_name:
        radio_name = "radio_desconocida"

    radio_url = input("URL del stream de la radio: ").strip()
    if not radio_url:
        print("[ERROR] La URL de la radio es obligatoria.")
        return

    dur_str = input("Duración de la captura en segundos [30]: ").strip()
    if not dur_str:
        dur_str = "30"
    try:
        duration = int(dur_str)
    except ValueError:
        print("[ERROR] La duración debe ser un número entero.")
        return

    lang = input("Idioma del audio (ej. es, en) [es]: ").strip() or "es"

    try:
        audio_path = capture_radio_stream(
            stream_url=radio_url,
            duration_seconds=duration,
        )
    except Exception as e:
        print(f"[ERROR] Falló la captura del stream: {e}")
        return

    print(f"[OK] Audio capturado en: {audio_path}")
    print("[INFO] Iniciando transcripción...")

    try:
        transcript = transcribe_audio(str(audio_path), language=lang)
    except Exception as e:
        print(f"[ERROR] Falló la transcripción: {e}")
        return

    transcripts_dir = Path("data") / "transcripts"
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    base_name = Path(audio_path).stem
    transcript_path = transcripts_dir / f"{base_name}.json"

    save_transcript_json(transcript, str(transcript_path))
    full_text = get_transcript_text(transcript)

    created_at = datetime.now(timezone.utc).isoformat()
    transcript_id = insert_transcript_record(
        source_type="radio",
        source_id=radio_name,
        audio_path=str(audio_path.resolve()),
        transcript_path=str(transcript_path.resolve()),
        radio_url=radio_url,
        created_at=created_at,
        language=lang,
        text=full_text,
    )

    print(f"[OK] Transcripción guardada en: {transcript_path}")
    print(f"[OK] Registro creado en BD con id: {transcript_id}")
    print("\nPrimeros 300 caracteres de la transcripción:")
    print("---------------------------------------------")
    print(full_text[:300] + ("..." if len(full_text) > 300 else ""))
    print("---------------------------------------------\n")


def _indexar_transcripcion_por_id(transcript_id: int):
    record = get_transcript_by_id(transcript_id)
    if record is None:
        print(f"[WARN] No se encontró transcripción con id={transcript_id}")
        return

    transcript_data = load_transcript_json(record["transcript_path"])
    segments = transcript_data.get("segments", [])
    if not segments:
        print(f"[WARN] La transcripción {transcript_id} no tiene segmentos; se omite.")
        return

    print(f"[INFO] Indexando transcripción {transcript_id} ({len(segments)} segmentos)...")
    count = add_transcript_to_index(transcript_id, segments)
    mark_transcript_indexed(transcript_id)
    print(f"[OK] Transcripción {transcript_id} indexada. Segmentos añadidos: {count}")


def opcion_2_indexar():
    print("\n=== 2) Indexar transcripciones en el índice vectorial ===")
    print("1) Indexar todas las transcripciones pendientes")
    print("2) Indexar una transcripción específica por ID")
    sub = input("Elige una opción [1/2]: ").strip() or "1"

    if sub == "1":
        pendientes = get_unindexed_transcripts()
        if not pendientes:
            print("[INFO] No hay transcripciones pendientes de indexar.")
            return
        for t in pendientes:
            _indexar_transcripcion_por_id(t["id"])
    elif sub == "2":
        id_str = input("ID de la transcripción: ").strip()
        try:
            t_id = int(id_str)
        except ValueError:
            print("[ERROR] El ID debe ser un entero.")
            return
        _indexar_transcripcion_por_id(t_id)
    else:
        print("[ERROR] Opción no válida.")


def opcion_3_busqueda_keyword():
    print("\n=== 3) Búsqueda por palabra clave ===")
    query = input("Ingresa la palabra o frase a buscar: ").strip()
    if not query:
        print("[ERROR] La consulta no puede estar vacía.")
        return

    top_str = input("Número máximo de resultados [5]: ").strip() or "5"
    try:
        top_k = int(top_str)
    except ValueError:
        top_k = 5

    results = keyword_search(query, limit=top_k)
    if not results:
        print("[INFO] No se encontraron resultados.")
        return

    for r in results:
        print("=" * 80)
        print(f"ID transcripción : {r['transcript_id']}")
        print(f"Fuente           : {r['source_type']} ({r['source_id']})")
        if r.get("radio_url"):
            print(f"Radio URL        : {r['radio_url']}")
        print(f"Fecha            : {r['created_at']}")
        print(f"Idioma           : {r['language']}")
        print(f"Snippet          : {r['snippet']}")
        print("=" * 80)


def opcion_4_busqueda_semantica():
    print("\n=== 4) Búsqueda semántica (vectorial) ===")
    query = input("Describe lo que quieres buscar (frase completa): ").strip()
    if not query:
        print("[ERROR] La consulta no puede estar vacía.")
        return

    top_str = input("Número máximo de resultados [5]: ").strip() or "5"
    try:
        top_k = int(top_str)
    except ValueError:
        top_k = 5

    results = semantic_search(query, top_k=top_k)
    if not results:
        print("[INFO] Sin resultados o índice vectorial vacío.")
        return

    for r in results:
        print("=" * 80)
        print(f"ID transcripción : {r['transcript_id']}")
        print(f"Segmento         : {r['segment_index']}")
        print(f"Tiempo (s)       : {r['start']} - {r['end']}")
        print(f"Score            : {r['score']:.4f}")
        print(f"Texto            : {r['text']}")
        print("=" * 80)


# ==========================
#   LOOP PRINCIPAL
# ==========================

def mostrar_menu():
    print("\n===================================")
    print("  MONITOREO RADIO + BÚSQUEDA IA")
    print("===================================")
    print("1) Capturar audio de radio y transcribir")
    print("2) Indexar transcripciones en el índice vectorial")
    print("3) Buscar por palabra clave")
    print("4) Buscar de forma semántica")
    print("5) Salir")


def main():
    init_db()

    while True:
        mostrar_menu()
        opcion = input("Elige una opción [1-5]: ").strip()

        if opcion == "1":
            opcion_1_capturar_y_transcribir()
        elif opcion == "2":
            opcion_2_indexar()
        elif opcion == "3":
            opcion_3_busqueda_keyword()
        elif opcion == "4":
            opcion_4_busqueda_semantica()
        elif opcion == "5":
            print("Saliendo... 👋")
            break
        else:
            print("[ERROR] Opción no válida. Intenta de nuevo.")


if __name__ == "__main__":
    main()
