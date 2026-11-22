import re

SKILL_ALIASES = {
    "Python": ["python", "python3"],
    "Java": ["java"],
    "C++": ["c++"],
    "C#": ["c#"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"],
    "SQL": ["sql", "mysql", "postgresql"],
    "MongoDB": ["mongodb"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"],
    "Scikit-learn": [
        "scikit-learn",
        "sklearn"
    ],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Keras": ["keras"],
    "Machine Learning": [
        "machine learning",
        "ml"
    ],
    "Deep Learning": [
        "deep learning",
        "dl"
    ],
    "Natural Language Processing": [
        "natural language processing",
        "nlp"
    ],
    "Computer Vision": [
        "computer vision"
    ],
    "FastAPI": ["fastapi"],
    "Flask": ["flask"],
    "Django": ["django"],
    "React": ["react", "react.js"],
    "Node.js": ["node.js", "nodejs"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Git": ["git", "github"],
    "Docker": ["docker"],
    "AWS": ["aws"],
    "Power BI": ["power bi"],
    "Tableau": ["tableau"],
    "Excel": ["excel", "microsoft excel"]
}


def extract_skills(text: str) -> list:
    extracted_skills = set()

    for canonical_skill, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
            if re.search(pattern, text, flags=re.IGNORECASE):
                extracted_skills.add(canonical_skill)
                break
    return sorted(extracted_skills)