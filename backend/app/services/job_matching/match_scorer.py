def calculate_match_score(semantic_score: float, skill_score: float)-> dict:
    semantic_score = max(0.0, min(100.0, semantic_score))
    skill_score = max(0.0, min(100.0, skill_score))
    overall_score = (semantic_score * 0.65 + skill_score * 0.35)
    return {
        "semantic_score": round(semantic_score, 2),
        "skill_score": round(skill_score, 2),
        "overall_match_score": round(overall_score, 2),
    }