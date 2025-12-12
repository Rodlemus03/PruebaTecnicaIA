from typing import Any, Dict, List, Tuple

from pathlib import Path
import json

from .vector_index import search_semantic
from .transcript_repository import DB_PATH, init_db
import sqlite3


def keyword_search(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """
    Búsqueda por palabra clave sobre el texto transcrito completo (columna text).
    Devuelve lista de resultados con info básica.
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        pattern = f"%{query}%"
        cur.execute(
            """
            SELECT id, source_type, source_id, audio_path, transcript_path,
                   radio_url, created_at, language, text
            FROM transcripts
            WHERE text LIKE ?
            LIMIT ?
            """,
            (pattern, limit),
        )
        rows = cur.fetchall()
        results: List[Dict[str, Any]] = []
        for row in rows:
            results.append(
                {
                    "transcript_id": row[0],
                    "source_type": row[1],
                    "source_id": row[2],
                    "audio_path": row[3],
                    "transcript_path": row[4],
                    "radio_url": row[5],
                    "created_at": row[6],
                    "language": row[7],
                    "snippet": build_snippet(row[8] or "", query),
                    "score": 1.0,
                }
            )
        return results
    finally:
        conn.close()


def build_snippet(text: str, query: str, window: int = 60) -> str:
    """
    Construye un snippet de texto alrededor de la primera ocurrencia de la query.
    """
    t_lower = text.lower()
    q_lower = query.lower()
    idx = t_lower.find(q_lower)
    if idx == -1:
        return text[:window] + "..." if len(text) > window else text

    start = max(0, idx - window // 2)
    end = min(len(text), idx + window // 2)
    snippet = text[start:end].strip()
    if start > 0:
        snippet = "..." + snippet
    if end < len(text):
        snippet = snippet + "..."
    return snippet


def semantic_search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Búsqueda semántica usando FAISS + metadata de segmentos.
    Cada resultado incluye texto del segmento y referencias.
    """
    raw_results: List[Tuple[Dict[str, Any], float]] = search_semantic(query, top_k=top_k)
    results: List[Dict[str, Any]] = []
    for meta, score in raw_results:
        results.append(
            {
                "transcript_id": meta["transcript_id"],
                "segment_index": meta["segment_index"],
                "start": meta.get("start"),
                "end": meta.get("end"),
                "text": meta.get("text"),
                "score": score,
            }
        )
    return results
