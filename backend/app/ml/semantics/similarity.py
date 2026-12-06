import numpy as np


def cosine_similarity(vector_a, vector_b) -> float:
    """Compute exact cosine similarity between two 1D embedding vectors in [-1.0, 1.0]."""
    vec_a = np.asarray(vector_a, dtype=np.float32).ravel()
    vec_b = np.asarray(vector_b, dtype=np.float32).ravel()

    if vec_a.shape != vec_b.shape:
        raise ValueError(
            f"Vector shape mismatch: {vec_a.shape} vs {vec_b.shape}."
        )

    norm_product = float(np.linalg.norm(vec_a) * np.linalg.norm(vec_b))
    if norm_product == 0.0:
        return 0.0

    similarity = float(np.dot(vec_a, vec_b)) / norm_product
    return float(np.clip(similarity, -1.0, 1.0))