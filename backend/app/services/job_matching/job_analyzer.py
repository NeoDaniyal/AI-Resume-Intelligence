from app.services.nlp.skills_extractor import extract_skills
from app.services.job_matching.jd_skill_extractor import extract_jd_skills
from app.services.job_matching.skill_gap_analyzer import analyze_skill_gap
from app.services.job_matching.match_scorer import calculate_match_score
from app.ml.semantics.embedding_model import generate_embedding
from app.ml.semantics.similarity import cosine_similarity

def analyze_resume_against_job(resume_text: str, job_description: str)-> dict:
    if not resume_text.strip():
        raise ValueError("Resume text is empty.")
    if not job_description.strip():
        raise ValueError("Job description is empty.")

    resume_skills = extract_skills(resume_text)
    required_skills = extract_jd_skills(job_description)
    skill_analysis = analyze_skill_gap(resume_skills, required_skills)
    resume_embedding = generate_embedding(resume_text)
    job_embedding = generate_embedding(job_description)
    raw_similarity = cosine_similarity(resume_embedding, job_embedding)
    semantic_score = (max(0.0, min(1.0, raw_similarity))*100)
    scores = calculate_match_score(semantic_score=semantic_score, skill_score=skill_analysis["skill_match_percentage"])

    return {
        "scores": scores,
        "resume_skills": sorted(resume_skills),
        "required_skills": required_skills,
        "skill_analysis": skill_analysis,
    }