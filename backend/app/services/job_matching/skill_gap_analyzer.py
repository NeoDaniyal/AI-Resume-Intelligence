def analyze_skill_gap(resume_skills: list[str], required_skills: list[str]) -> dict:
    resume_skill_set = {skill.lower().strip() for skill in resume_skills}
    required_skill_set = {skill.lower().strip() for skill in required_skills}

    matched_skills = resume_skill_set & required_skill_set
    missing_skills = required_skill_set - resume_skill_set

    match_percentage = (
        len(matched_skills) / len(required_skill_set) * 100
        if required_skill_set
        else 0.0
    )

    return {
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "total_required_skills": len(required_skill_set),
        "matched_count": len(matched_skills),
        "missing_count": len(missing_skills),
        "skill_match_percentage": round(match_percentage, 2),
    }