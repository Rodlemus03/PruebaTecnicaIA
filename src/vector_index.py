from pathlib import Path
from typing import Any, Dict, List, Tuple

import json
import numpy as np
import faiss  # type: ignore

from .embeddings_service import embed_texts

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_DIR = BASE_DIR / "vector_index"
INDEX_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "metadata.json"


def _ensure_index_dir() -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)


# =====================================================
#                   METADATA (ROBUSTO)
# =====================================================

def _load_metadata() -> List[Dict[str, Any]]:
    """Carga metadata; si no existe, está vacía o corrupta → lista vacía."""
    _ensure_index_dir()

    if not METADATA_PATH.exists() or METADATA_PATH.stat().st_size == 0:
        return []

    try:
        with METADATA_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print("[WARN] metadata.json está vacío o corrupto. Se reinicia.")
        return []


def _save_metadata(metadata: List[Dict[str, Any]]) -> None:
    with METADATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


# =====================================================
#                   FAISS INDEX (ROBUSTO)
# =====================================================

def _create_index(dim: int) -> faiss.Index:
    """Crea índice FAISS nuevo para similitud coseno (IP normalizado)."""
    index = faiss.IndexFlatIP(dim)
    return index


def _load_index(dim: int) -> faiss.Index:
    """
    Carga índice FAISS:
      - Si no existe → crear
      - Si existe pero está vacío → crear
      - Si está corrupto → crear
      - Si la dimensión no coincide → crear
    """
    _ensure_index_dir()

    # Caso: índice no existe o está vacío
    if not INDEX_PATH.exists() or INDEX_PATH.stat().st_size == 0:
        print("[INFO] Creando índice FAISS nuevo (no existía).")
        index = _create_index(dim)
        faiss.write_index(index, str(INDEX_PATH))
        return index

    # Intentar cargar índice existente
    try:
        index = faiss.read_index(str(INDEX_PATH))
    except Exception as e:
        print(f"[WARN] no se pudo leer faiss.index ({e}). Se recrea desde cero.")
        index = _create_index(dim)
        faiss.write_index(index, str(INDEX_PATH))
        return index

    # Validar dimensión
    if index.d != dim:
        print(f"[WARN] Dimensión del índice ({index.d}) != esperada ({dim}). Se recrea.")
        index = _create_index(dim)
        faiss.write_index(index, str(INDEX_PATH))
        return index

    return index


def _save_index(index: faiss.Index) -> None:
    faiss.write_index(index, str(INDEX_PATH))


# =====================================================
#                   INDEXAR TRANSCRIPCIÓN
# =====================================================

def add_transcript_to_index(
    transcript_db_id: int,
    segments: List[Dict[str, Any]],
) -> int:
    """
    Indexa todos los segmentos NO VACÍOS de una transcripción.
    Devuelve la cantidad de segmentos indexados.
    """
    texts: List[str] = []
    meta_entries: List[Dict[str, Any]] = []

    for i, seg in enumerate(segments):
        text = (seg.get("text") or "").strip()
        if not text:
            continue

        start = seg.get("start")
        end = seg.get("end")

        meta_entries.append(
            {
                "transcript_id": transcript_db_id,
                "segment_index": i,
                "start": start,
                "end": end,
                "text": text,
            }
        )
        texts.append(text)

    if not texts:
        return 0

    # Embeddings y normalización para similitud coseno
    embs = embed_texts(texts)
    faiss.normalize_L2(embs)

    # Cargar índice + metadata existentes
    metadata = _load_metadata()
    index = _load_index(embs.shape[1])

    # Agregar embeddings al índice
    index.add(embs)

    # Actualizar metadata
    metadata.extend(meta_entries)

    # Guardar todo
    _save_index(index)
    _save_metadata(metadata)

    return len(texts)


# =====================================================
#                   BÚSQUEDA SEMÁNTICA
# =====================================================

def search_semantic(
    query: str,
    top_k: int = 5,
) -> List[Tuple[Dict[str, Any], float]]:
    """
    Búsqueda vectorial en FAISS.
    Retorna lista de tuplas (metadata, score).
    """
    metadata = _load_metadata()
    if not metadata:
        return []

    if not INDEX_PATH.exists() or INDEX_PATH.stat().st_size == 0:
        print("[WARN] No hay índice FAISS creado todavía.")
        return []

    try:
        index = faiss.read_index(str(INDEX_PATH))
    except Exception as e:
        print(f"[ERROR] No se pudo leer faiss.index ({e})")
        return []

    from .embeddings_service import embed_query

    q_emb = embed_query(query)  # shape (1, dim)
    faiss.normalize_L2(q_emb)

    scores, idxs = index.search(q_emb, top_k)

    results: List[Tuple[Dict[str, Any], float]] = []
    for score, idx in zip(scores[0], idxs[0]):
        if idx < 0:
            continue
        if idx >= len(metadata):
            continue
        results.append((metadata[int(idx)], float(score)))

    return results
