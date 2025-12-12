import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
TRANSCRIPTS_DIR = BASE_DIR / "data" / "transcripts"
DB_PATH = BASE_DIR / "data" / "transcripts.db"


def _ensure_dirs() -> None:
    TRANSCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    """
    Crea la base de datos SQLite y la tabla de transcripciones si no existen.
    """
    _ensure_dirs()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS transcripts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_type TEXT,         -- 'radio' o 'file'
                source_id TEXT,           -- identificador lógico (ej. nombre base)
                audio_path TEXT,
                transcript_path TEXT,
                radio_url TEXT,
                created_at TEXT,
                language TEXT,
                text TEXT,
                indexed INTEGER DEFAULT 0  -- 0=no indexado, 1=indexado en FAISS
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def save_transcript_json(transcript: Dict[str, Any], output_path: str) -> None:
    """
    Guarda la transcripción (dict) en un archivo JSON.
    """
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        json.dump(transcript, f, ensure_ascii=False, indent=2)


def load_transcript_json(path: str) -> Dict[str, Any]:
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"No se encontró el archivo de transcripción: {file_path}")

    with file_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def get_transcript_text(transcript: Dict[str, Any]) -> str:
    """
    Devuelve el texto completo de una transcripción.
    Fallback: concatena segmentos si no hubiera 'text'.
    """
    text = transcript.get("text")
    if isinstance(text, str) and text.strip():
        return text.strip()

    segments = transcript.get("segments") or []
    if segments:
        joined = " ".join(seg.get("text", "") for seg in segments)
        return joined.strip()

    return ""


def insert_transcript_record(
    *,
    source_type: str,
    source_id: str,
    audio_path: str,
    transcript_path: str,
    radio_url: Optional[str],
    created_at: str,
    language: str,
    text: str,
) -> int:
    """
    Inserta un registro de transcripción en la tabla y devuelve el ID.
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO transcripts (
                source_type,
                source_id,
                audio_path,
                transcript_path,
                radio_url,
                created_at,
                language,
                text,
                indexed
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)
            """,
            (
                source_type,
                source_id,
                str(audio_path),
                str(transcript_path),
                radio_url,
                created_at,
                language,
                text,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def mark_transcript_indexed(transcript_id: int) -> None:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("UPDATE transcripts SET indexed = 1 WHERE id = ?", (transcript_id,))
        conn.commit()
    finally:
        conn.close()


def get_unindexed_transcripts() -> List[Dict[str, Any]]:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, transcript_path, language FROM transcripts WHERE indexed = 0")
        rows = cur.fetchall()
        return [
            {
                "id": row[0],
                "transcript_path": row[1],
                "language": row[2],
            }
            for row in rows
        ]
    finally:
        conn.close()


def get_transcript_by_id(transcript_id: int) -> Optional[Dict[str, Any]]:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id, source_type, source_id, audio_path, transcript_path,
                   radio_url, created_at, language, text, indexed
            FROM transcripts WHERE id = ?
            """,
            (transcript_id,),
        )
        row = cur.fetchone()
        if row is None:
            return None
        return {
            "id": row[0],
            "source_type": row[1],
            "source_id": row[2],
            "audio_path": row[3],
            "transcript_path": row[4],
            "radio_url": row[5],
            "created_at": row[6],
            "language": row[7],
            "text": row[8],
            "indexed": row[9],
        }
    finally:
        conn.close()
