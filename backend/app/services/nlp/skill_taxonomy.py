
SKILL_CATEGORIES = {

    "programming_languages": [
        "Python",
        "Java",
        "C++",
        "C#",
        "JavaScript",
        "TypeScript"
    ],

    "data_science": [
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "Matplotlib",
        "Machine Learning",
        "Deep Learning",
        "Natural Language Processing",
        "Computer Vision"
    ],

    "databases": [
        "SQL",
        "MongoDB"
    ],

    "frameworks": [
        "TensorFlow",
        "PyTorch",
        "Keras",
        "FastAPI",
        "Flask",
        "Django",
        "React",
        "Node.js"
    ],

    "tools": [
        "Git",
        "Docker",
        "AWS",
        "Power BI",
        "Tableau",
        "Excel"
    ]
}


def categorize_skills(skills: list) -> dict:

    categorized = {}

    for category, category_skills in (
        SKILL_CATEGORIES.items()
    ):

        categorized[category] = [
            skill
            for skill in skills
            if skill in category_skills
        ]

    return categorized
