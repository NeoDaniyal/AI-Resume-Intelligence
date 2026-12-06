SKILL_ALIASES: dict[str, str] = {
    "js": "javascript",
    "ts": "typescript",
    "node": "node.js",
    "nodejs": "node.js",
    "reactjs": "react",
    "react.js": "react",
    "nextjs": "next.js",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "sklearn": "scikit-learn",
    "tf": "tensorflow",
    "cv": "computer vision",
    "nlp": "natural language processing",
    "ml": "machine learning",
    "dl": "deep learning",
    "k8s": "kubernetes",
    "aws": "amazon web services",
    "gcp": "google cloud platform",
}


def _normalize_skill_key(skill: str) -> str:
    cleaned = skill.lower().strip()
    return SKILL_ALIASES.get(cleaned, cleaned)


def _build_canonical_map(skills: list[str]) -> dict[str, str]:
    """Map normalized skill keys to clean display names."""
    mapping: dict[str, str] = {}
    for raw in skills:
        cleaned = raw.strip()
        if not cleaned:
            continue
        key = _normalize_skill_key(cleaned)
        if key not in mapping or (mapping[key].islower() and not cleaned.islower()):
            mapping[key] = cleaned
    return mapping


def analyze_skill_gap(resume_skills: list[str], required_skills: list[str]) -> dict:
    resume_map = _build_canonical_map(resume_skills)
    required_map = _build_canonical_map(required_skills)

    resume_keys = set(resume_map.keys())
    required_keys = set(required_map.keys())

    matched_keys = resume_keys & required_keys
    missing_keys = required_keys - resume_keys
    extra_keys = resume_keys - required_keys

    # Prefer JD display casing for matched/missing skills so they match the job post
    matched_skills = sorted(
        (required_map.get(k) or resume_map[k] for k in matched_keys),
        key=str.lower,
    )
    missing_skills = sorted(
        (required_map[k] for k in missing_keys),
        key=str.lower,
    )
    extra_skills = sorted(
        (resume_map[k] for k in extra_keys),
        key=str.lower,
    )

    match_percentage = (
        (len(matched_keys) / len(required_keys)) * 100
        if required_keys
        else 0.0
    )

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "extra_skills": extra_skills,
        "total_required_skills": len(required_keys),
        "matched_count": len(matched_keys),
        "missing_count": len(missing_keys),
        "skill_match_percentage": round(match_percentage, 2),
    }