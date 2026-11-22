from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)

def generate_embedding(text:str):
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    embedding = model.encode(text, normalize_embeddings=False)
    return embedding