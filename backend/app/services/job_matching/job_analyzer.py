from app.services.nlp.skills_extractor import extract_skills
from app.services.job_matching.jd_skill_extractor import (
    extract_jd_skills,
    extract_jd_skill_breakdown,
)
from app.services.job_matching.skill_gap_analyzer import analyze_skill_gap
from app.services.job_matching.match_scorer import calculate_match_score
from app.ml.semantics.embedding_model import generate_embedding
from app.ml.semantics.similarity import cosine_similarity


def _build_ats_recommendations(
    overall_score: float,
    semantic_score: float,
    skill_score: float,
    missing_required: list[str],
) -> list[str]:
    recommendations: list[str] = []

    if missing_required:
        top_missing = ", ".join(missing_required[:5])
        recommendations.append(
            f"Add high-priority job keywords you actually possess: {top_missing}."
        )
    if semantic_score < 65.0:
        recommendations.append(
            "Align your professional summary and project bullet phrasing closer to the job's core responsibilities."
        )
    if skill_score >= 75.0 and semantic_score < 60.0:
        recommendations.append(
            "You have strong technical skills, but your bullet points lack context—quantify how you applied those tools."
        )
    if overall_score >= 80.0 and not missing_required:
        recommendations.append(
            "Strong ATS alignment. Focus on tailoring your top 3 project/experience bullets for maximum recruiter impact."
        )

    return recommendations


def analyze_resume_against_job(resume_text: str, job_description: str) -> dict:
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty.")
    if not job_description or not job_description.strip():
        raise ValueError("Job description is empty.")

    resume_skills = sorted(set(extract_skills(resume_text)), key=str.lower)
    jd_breakdown = extract_jd_skill_breakdown(job_description)
    required_skills = jd_breakdown["all_skills"] or extract_jd_skills(job_description)

    skill_analysis = analyze_skill_gap(resume_skills, required_skills)

    resume_embedding = generate_embedding(resume_text)
    job_embedding = generate_embedding(job_description)
    raw_similarity = float(cosine_similarity(resume_embedding, job_embedding))
    semantic_score = round(max(0.0, min(1.0, raw_similarity)) * 100, 2)

    skill_score = float(skill_analysis.get("skill_match_percentage", 0.0))
    scores = calculate_match_score(
        semantic_score=semantic_score,
        skill_score=skill_score,
    )

    overall_score = round(
        float(scores.get("overall_score", scores.get("final_score", semantic_score))),
        1,
    )
    matched_skills = skill_analysis.get("matched_skills", [])
    missing_skills = skill_analysis.get("missing_skills", [])

    # Prioritize core missing skills over nice-to-have skills
    preferred_lower = {s.lower() for s in jd_breakdown["preferred_skills"]}
    missing_required = [s for s in missing_skills if s.lower() not in preferred_lower]
    missing_preferred = [s for s in missing_skills if s.lower() in preferred_lower]

    recommendations = _build_ats_recommendations(
        overall_score=overall_score,
        semantic_score=semantic_score,
        skill_score=skill_score,
        missing_required=missing_required,
    )

    return {
        # Flattened fields for Resume.io Studio JobMatching.jsx
        "match_score": overall_score,
        "semantic_score": semantic_score,
        "skill_match_percentage": round(skill_score, 1),
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "missing_required_skills": missing_required,
        "missing_preferred_skills": missing_preferred,
        "recommendations": recommendations,
        # Preserved structured fields for backward compatibility
        "scores": scores,
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "skill_analysis": skill_analysis,
    }