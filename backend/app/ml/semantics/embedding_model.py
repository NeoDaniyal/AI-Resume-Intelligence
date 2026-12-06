from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """Load and cache the SentenceTransformer model on first use."""
    return SentenceTransformer(MODEL_NAME)


def generate_embedding(text: str, normalize: bool = True) -> np.ndarray:
    """Generate a 384-d semantic embedding vector for a single text string."""
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    model = get_embedding_model()
    embedding = model.encode(
        text.strip(),
        normalize_embeddings=normalize,
        show_progress_bar=False,
    )
    return np.asarray(embedding, dtype=np.float32)


def generate_embeddings(texts: list[str], normalize: bool = True) -> np.ndarray:
    """Batch-encode multiple texts efficiently for job catalog matching."""
    cleaned = [t.strip() for t in texts if t and t.strip()]
    if not cleaned:
        raise ValueError("Input text list cannot be empty.")

    model = get_embedding_model()
    embeddings = model.encode(
        cleaned,
        batch_size=32,
        normalize_embeddings=normalize,
        show_progress_bar=False,
    )
    return np.asarray(embeddings, dtype=np.float32)