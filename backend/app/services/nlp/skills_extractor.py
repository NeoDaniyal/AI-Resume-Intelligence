import re

SKILL_ALIASES: dict[str, list[str]] = {
    # Programming Languages
    "Python": ["python", "python3"],
    "Java": ["java"],
    "C++": ["c++"],
    "C#": ["c#"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript", "ts"],
    "R": ["r programming", "r studio", "rstudio"],
    "Bash": ["bash", "shell scripting"],

    # Data Science & AI
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"],
    "Seaborn": ["seaborn"],
    "Plotly": ["plotly"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "XGBoost": ["xgboost"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Keras": ["keras"],
    "Hugging Face": ["hugging face", "huggingface", "transformers"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "dl"],
    "Natural Language Processing": ["natural language processing", "nlp"],
    "Computer Vision": ["computer vision", "opencv", "yolo"],
    "TF-IDF": ["tf-idf", "tfidf"],
    "Feature Engineering": ["feature engineering"],
    "Data Analysis": ["data analysis", "exploratory data analysis", "eda"],
    "Statistics": ["statistics", "statistical analysis"],

    # Databases
    "SQL": ["sql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "MongoDB": ["mongodb", "mongo"],
    "Redis": ["redis"],
    "SQLite": ["sqlite"],

    # Web & Backend Frameworks
    "FastAPI": ["fastapi"],
    "Flask": ["flask"],
    "Django": ["django"],
    "Streamlit": ["streamlit"],
    "React": ["react", "react.js", "reactjs"],
    "Next.js": ["next.js", "nextjs"],
    "Node.js": ["node.js", "nodejs"],
    "Express": ["express.js", "expressjs"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Tailwind CSS": ["tailwind css", "tailwindcss"],
    "REST API": ["rest api", "restful api", "rest apis"],

    # Tools, DevOps & Cloud
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "GCP": ["gcp", "google cloud platform", "google cloud"],
    "Azure": ["azure", "microsoft azure"],
    "Linux": ["linux"],
    "Ollama": ["ollama"],
    "Power BI": ["power bi"],
    "Tableau": ["tableau"],
    "Excel": ["excel", "microsoft excel"],
}

# Precompile regex patterns once for fast inference
_COMPILED_SKILL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        canonical_skill,
        re.compile(
            r"(?<!\w)(?:"
            + "|".join(re.escape(alias) for alias in aliases)
            + r")(?!\w)",
            flags=re.IGNORECASE,
        ),
    )
    for canonical_skill, aliases in SKILL_ALIASES.items()
]


def extract_skills(text: str) -> list[str]:
    if not text or not text.strip():
        return []

    extracted_skills = {
        canonical_skill
        for canonical_skill, pattern in _COMPILED_SKILL_PATTERNS
        if pattern.search(text)
    }
    return sorted(extracted_skills, key=str.lower)