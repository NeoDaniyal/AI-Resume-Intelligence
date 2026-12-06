import re
from app.services.nlp.skills_extractor import extract_skills

PREFERRED_SECTION_RE = re.compile(
    r"(?:nice to have|preferred qualifications|preferred skills|bonus points|good to have|optional)[:\s]*",
    re.IGNORECASE,
)


def _deduplicate_canonical(skills: list[str]) -> list[str]:
    """Deduplicate skills case-insensitively while preserving clean capitalization."""
    seen: dict[str, str] = {}
    for raw in skills:
        cleaned = raw.strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        # Prefer properly cased version (e.g., 'FastAPI' or 'Python') over all-lowercase
        if key not in seen or (seen[key].islower() and not cleaned.islower()):
            seen[key] = cleaned
    return sorted(seen.values(), key=str.lower)


def extract_jd_skills(job_description: str) -> list[str]:
    """Extract a sorted, case-insensitively deduplicated list of skills from a JD."""
    if not job_description or not job_description.strip():
        return []
    extracted_skills = extract_skills(job_description)
    return _deduplicate_canonical(extracted_skills)


def extract_jd_skill_breakdown(job_description: str) -> dict[str, list[str]]:
    """
    Split extracted JD skills into 'required' and 'preferred' buckets
    so the ATS gap analyzer can weight core requirements higher.
    """
    if not job_description or not job_description.strip():
        return {"all_skills": [], "required_skills": [], "preferred_skills": []}

    all_skills = extract_jd_skills(job_description)
    parts = PREFERRED_SECTION_RE.split(job_description, maxsplit=1)

    if len(parts) < 2:
        return {
            "all_skills": all_skills,
            "required_skills": all_skills,
            "preferred_skills": [],
        }

    required_raw = extract_skills(parts[0])
    preferred_raw = extract_skills(parts[1])

    required_skills = _deduplicate_canonical(required_raw)
    required_keys = {s.lower() for s in required_skills}
    preferred_skills = [
        s for s in _deduplicate_canonical(preferred_raw) if s.lower() not in required_keys
    ]

    return {
        "all_skills": all_skills,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
    }