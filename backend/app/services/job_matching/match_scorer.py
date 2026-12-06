def _classify_match_tier(score: float) -> dict[str, str]:
    if score >= 80.0:
        return {
            "match_level": "Strong Fit",
            "status_color": "green",
            "summary": "High alignment across both technical skills and domain context.",
        }
    if score >= 65.0:
        return {
            "match_level": "Good Potential",
            "status_color": "blue",
            "summary": "Solid foundation; adding a few missing keywords will make this competitive.",
        }
    if score >= 45.0:
        return {
            "match_level": "Moderate Fit",
            "status_color": "amber",
            "summary": "Partial overlap; tailor your summary and highlight relevant project tools.",
        }
    return {
        "match_level": "Low Alignment",
        "status_color": "red",
        "summary": "Significant skill or role mismatch with this job description.",
    }


def calculate_match_score(
    semantic_score: float,
    skill_score: float,
    semantic_weight: float = 0.65,
    skill_weight: float = 0.35,
) -> dict:
    semantic_score = max(0.0, min(100.0, float(semantic_score)))
    skill_score = max(0.0, min(100.0, float(skill_score)))

    total_weight = semantic_weight + skill_weight
    if total_weight <= 0:
        semantic_weight, skill_weight = 0.65, 0.35
    else:
        semantic_weight /= total_weight
        skill_weight /= total_weight

    overall_score = round(
        (semantic_score * semantic_weight) + (skill_score * skill_weight), 2
    )
    tier = _classify_match_tier(overall_score)

    return {
        "semantic_score": round(semantic_score, 2),
        "skill_score": round(skill_score, 2),
        "overall_match_score": overall_score,
        "overall_score": overall_score,
        "match_level": tier["match_level"],
        "status_color": tier["status_color"],
        "fit_summary": tier["summary"],
        "weights": {
            "semantic": round(semantic_weight, 2),
            "skills": round(skill_weight, 2),
        },
    }