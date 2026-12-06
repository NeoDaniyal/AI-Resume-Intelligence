from app.ml.semantics.semantic_matcher import match_jobs


def predict_job_role(resume_text: str, top_k: int = 3) -> dict:
    """Predict the best-matching job role and top candidates using semantic embeddings."""
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    matches = match_jobs(resume_text, top_k=top_k)
    if not matches:
        return {
            "predicted_role": "Unknown",
            "confidence": 0.0,
            "top_predictions": [],
        }

    top = matches[0]
    return {
        "predicted_role": top["title"],
        "confidence": top["similarity_score"],
        "match_percentage": top["match_percentage"],
        "top_predictions": [
            {
                "role": item["title"],
                "confidence": item["similarity_score"],
                "match_percentage": item["match_percentage"],
            }
            for item in matches
        ],
    }