from functools import lru_cache
import re
import numpy as np
from app.ml.semantics.embedding_model import (
    generate_embedding,
    generate_embeddings,
)
from app.ml.semantics.job_database import JOB_DESCRIPTIONS
from app.ml.semantics.similarity import cosine_similarity


@lru_cache(maxsize=1)
def _get_job_embeddings() -> dict[str, np.ndarray]:
    """Lazily batch-encode all catalog job descriptions once and cache in memory."""
    descriptions = [job["description"] for job in JOB_DESCRIPTIONS]
    vectors = generate_embeddings(descriptions, normalize=True)
    return {
        job["job_id"]: vector
        for job, vector in zip(JOB_DESCRIPTIONS, vectors)
    }


def _evaluate_skill_overlap(
    resume_text: str, required_skills: list[str]
) -> tuple[list[str], list[str]]:
    lowered = resume_text.lower()
    matched: list[str] = []
    missing: list[str] = []

    for skill in required_skills:
        pattern = rf"(?<![A-Za-z0-9]){re.escape(skill.lower())}(?![A-Za-z0-9])"
        if re.search(pattern, lowered):
            matched.append(skill)
        else:
            missing.append(skill)

    return matched, missing


def match_jobs(resume_text: str, top_k: int | None = None) -> list[dict]:
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    resume_embedding = generate_embedding(resume_text, normalize=True)
    job_embeddings = _get_job_embeddings()

    results: list[dict] = []
    for job in JOB_DESCRIPTIONS:
        job_embedding = job_embeddings[job["job_id"]]
        similarity = float(cosine_similarity(resume_embedding, job_embedding))
        required_skills = job.get("required_skills", [])
        matched_skills, missing_skills = _evaluate_skill_overlap(
            resume_text, required_skills
        )

        results.append(
            {
                "job_id": job["job_id"],
                "title": job["title"],
                "similarity_score": round(similarity, 4),
                "match_percentage": round(max(0.0, min(similarity, 1.0)) * 100, 1),
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
            }
        )

    ranked = sorted(
        results,
        key=lambda item: item["similarity_score"],
        reverse=True,
    )
    return ranked[:top_k] if top_k is not None else ranked