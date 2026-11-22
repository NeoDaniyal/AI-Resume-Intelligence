import numpy as np

def cosine_similarity(vector_a, vector_b):
    vector_a = np.asarray(vector_a)
    vector_b = np.asarray(vector_b)
    similarity = np.dot(vector_a, vector_b)
    return float(similarity)