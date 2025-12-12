from typing import List
import numpy as np

_semantic_model = None


def load_semantic_model():
    global _semantic_model
    if _semantic_model is not None:
        return _semantic_model

    print("[INFO] Cargando modelo de embeddings (sentence-transformers)...")
    from sentence_transformers import SentenceTransformer  # type: ignore

    _semantic_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    print("[INFO] Modelo de embeddings cargado.")
    return _semantic_model


def embed_texts(texts: List[str]) -> np.ndarray:
    """
    Calcula embeddings para una lista de textos.
    Devuelve un array NumPy de shape (n, dim).
    """
    if not texts:
        return np.zeros((0, 384), dtype="float32")  # 384 = dim de MiniLM
    model = load_semantic_model()
    embs = model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
    return embs.astype("float32")


def embed_query(query: str) -> np.ndarray:
    """
    Calcula embedding para una consulta.
    """
    model = load_semantic_model()
    emb = model.encode([query], convert_to_numpy=True, show_progress_bar=False)
    return emb.astype("float32")
