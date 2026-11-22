from app.services.nlp.skills_extractor import extract_skills

def extract_jd_skills(job_description: str) ->list[str]:
    if not job_description:
        return []
    extracted_skills = extract_skills(job_description)
    return sorted(set(extracted_skills), key=str.lower)