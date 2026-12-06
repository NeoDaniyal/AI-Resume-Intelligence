SKILL_CATEGORIES: dict[str, list[str]] = {
    "programming_languages": [
        "Python",
        "Java",
        "C++",
        "C#",
        "JavaScript",
        "TypeScript",
        "R",
        "Go",
        "Bash",
    ],
    "data_science": [
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "Matplotlib",
        "Seaborn",
        "Plotly",
        "Machine Learning",
        "Deep Learning",
        "Natural Language Processing",
        "Computer Vision",
        "XGBoost",
        "TF-IDF",
        "Feature Engineering",
        "Data Analysis",
        "Statistics",
    ],
    "databases": [
        "SQL",
        "PostgreSQL",
        "MySQL",
        "MongoDB",
        "Redis",
        "SQLite",
    ],
    "frameworks": [
        "TensorFlow",
        "PyTorch",
        "Keras",
        "Hugging Face",
        "FastAPI",
        "Flask",
        "Django",
        "React",
        "Node.js",
        "Express",
        "Streamlit",
        "Tailwind CSS",
    ],
    "tools": [
        "Git",
        "GitHub",
        "Docker",
        "Kubernetes",
        "AWS",
        "GCP",
        "Azure",
        "Power BI",
        "Tableau",
        "Excel",
        "Linux",
        "Ollama",
    ],
}

CATEGORY_DISPLAY_NAMES: dict[str, str] = {
    "programming_languages": "Programming Languages",
    "data_science": "Data Science & AI",
    "databases": "Databases",
    "frameworks": "Frameworks & Libraries",
    "tools": "Tools & Cloud",
    "other": "Additional Skills",
}

# Build lowercase -> (category_key, canonical_name) lookup once at import time
_SKILL_LOOKUP: dict[str, tuple[str, str]] = {
    skill.lower(): (category, skill)
    for category, items in SKILL_CATEGORIES.items()
    for skill in items
}


def categorize_skills(
    skills: list[str],
    include_empty: bool = False,
) -> dict[str, list[str]]:
    """
    Group extracted skills into canonical domain categories case-insensitively,
    preserving unmatched skills in 'other' so no candidate skills are lost.
    """
    categorized: dict[str, list[str]] = {
        category: [] for category in SKILL_CATEGORIES
    }
    categorized["other"] = []

    seen: set[str] = set()
    for raw_skill in skills or []:
        cleaned = raw_skill.strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key in seen:
            continue
        seen.add(key)

        if key in _SKILL_LOOKUP:
            category, canonical_name = _SKILL_LOOKUP[key]
            categorized[category].append(canonical_name)
        else:
            categorized["other"].append(cleaned)

    for category in categorized:
        categorized[category].sort(key=str.lower)

    if not include_empty:
        categorized = {k: v for k, v in categorized.items() if v}

    return categorized