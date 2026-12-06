import logging
from app.services.nlp.preprocessing import preprocess_resume
from app.services.nlp.section_extractor import extract_sections
from app.services.nlp.skills_extractor import extract_skills
from app.services.nlp.entity_extractor import extract_entities
from app.services.nlp.contact_extractor import extract_contact_info
from app.services.nlp.education_extractor import extract_education
from app.services.nlp.experience_extractor import extract_experience
from app.services.nlp.project_extractor import extract_projects
from app.services.nlp.certification_extractor import (
    extract_certifications,
    extract_certification_names,
)

logger = logging.getLogger(__name__)

CORE_SECTIONS = ("summary", "experience", "projects", "education", "skills")


def _compute_ats_readiness(
    sections: dict,
    skills: list[str],
    contact_primary: dict,
    word_count: int,
) -> dict:
    present_sections = [
        sec for sec in CORE_SECTIONS if str(sections.get(sec, "")).strip()
    ]
    missing_sections = [
        sec for sec in CORE_SECTIONS if sec not in present_sections
    ]

    score = 0
    # 1. Contact info (25 pts)
    if contact_primary.get("email"):
        score += 10
    if contact_primary.get("phone"):
        score += 10
    if contact_primary.get("linkedin") or contact_primary.get("github"):
        score += 5

    # 2. Core sections (40 pts)
    score += int((len(present_sections) / len(CORE_SECTIONS)) * 40)

    # 3. Skills density (25 pts)
    score += min(25, len(skills) * 3)

    # 4. Optimal length 250-900 words (10 pts)
    if 200 <= word_count <= 1000:
        score += 10
    elif word_count >= 100:
        score += 5

    return {
        "score": min(100, score),
        "present_sections": present_sections,
        "missing_sections": missing_sections,
        "word_count": word_count,
        "skill_count": len(skills),
    }


def _try_predict_role(cleaned_text: str) -> dict | None:
    """Optionally attach ML role prediction if the classifier module is available."""
    try:
        from app.ml.classification.role_classifier import predict_job_role

        return predict_job_role(cleaned_text)
    except Exception as exc:
        logger.debug("Role prediction skipped in analyze_resume: %s", exc)
        return None


def analyze_resume(text: str) -> dict:
    if not text or not text.strip():
        raise ValueError("Resume text cannot be empty.")

    # 1. NLP preprocessing
    processed = preprocess_resume(text)

    # 2. Section identification
    sections = extract_sections(text) or {}

    # 3. Skills extraction (sorted, deduplicated)
    raw_skills = extract_skills(text) or []
    skills = sorted(dict.fromkeys(s.strip() for s in raw_skills if s.strip()), key=str.lower)

    # 4. Named Entity Recognition
    entities = extract_entities(text)

    # 5. Structured extraction for Resume.io Studio builder & preview
    contact_info = extract_contact_info(text)
    inferred = entities.get("inferred_profile", {})
    education = extract_education(sections.get("education") or text)
    experience = extract_experience(sections.get("experience") or "")
    projects = extract_projects(sections)
    certifications_detailed = extract_certifications(sections)
    certification_names = extract_certification_names(sections)

    primary_contact = contact_info.get("primary", {})
    personal_info = {
        "full_name": inferred.get("full_name") or "",
        "email": primary_contact.get("email") or "",
        "phone": primary_contact.get("phone") or "",
        "location": inferred.get("location") or "",
        "linkedin": primary_contact.get("linkedin") or "",
        "github": primary_contact.get("github") or "",
        "portfolio": primary_contact.get("portfolio") or "",
    }

    structured_data = {
        "personal_info": personal_info,
        "professional_summary": str(sections.get("summary", "")).strip(),
        "education": education,
        "experience": experience,
        "projects": projects,
        "skills": skills,
        "certifications": certification_names,
        "certifications_detailed": certifications_detailed,
    }

    # 6. Optional ML role prediction & ATS readiness score
    role_prediction = _try_predict_role(processed.get("cleaned_text") or text)
    ats_readiness = _compute_ats_readiness(
        sections=sections,
        skills=skills,
        contact_primary=primary_contact,
        word_count=len(text.split()),
    )

    return {
        "skills": skills,
        "sections": sections,
        "entities": entities,
        "contact_info": contact_info,
        "structured_data": structured_data,
        "role_prediction": role_prediction,
        "ats_readiness": ats_readiness,
        "preprocessing": {
            "token_count": len(processed.get("tokens", [])),
            "filtered_token_count": len(processed.get("filtered_tokens", [])),
            "lemmatized_tokens": processed.get("lemmatized_tokens", []),
        },
    }