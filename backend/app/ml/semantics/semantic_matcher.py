from app.ml.semantics.embedding_model import generate_embedding

from app.ml.semantics.similarity import cosine_similarity

from app.ml.semantics.job_database import JOB_DESCRIPTIONS


JOB_EMBEDDINGS = {
    job["job_id"]: generate_embedding(
        job["description"]
    )
    for job in JOB_DESCRIPTIONS
}


def match_jobs(resume_text: str):

    resume_embedding = generate_embedding(
        resume_text
    )

    results = []

    for job in JOB_DESCRIPTIONS:

        job_embedding = JOB_EMBEDDINGS[
            job["job_id"]
        ]

        similarity = cosine_similarity(
            resume_embedding,
            job_embedding
        )

        results.append({
            "job_id": job["job_id"],
            "title": job["title"],
            "similarity_score": round(
                similarity,
                4
            )
        })

    return sorted(
        results,
        key=lambda item: item["similarity_score"],
        reverse=True
    )