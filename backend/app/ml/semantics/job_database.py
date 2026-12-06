import inspect
from typing import TypedDict


class JobProfile(TypedDict):
    job_id: str
    title: str
    description: str
    required_skills: list[str]


RAW_JOB_DESCRIPTIONS: list[JobProfile] = [
    {
        "job_id": "JD001",
        "title": "Data Scientist",
        "description": """
        We are looking for a Data Scientist with experience in Python, SQL,
        statistics, machine learning, data analysis, feature engineering,
        and predictive modelling.
        """,
        "required_skills": [
            "Python",
            "SQL",
            "Statistics",
            "Machine Learning",
            "Data Analysis",
            "Predictive Modeling",
        ],
    },
    {
        "job_id": "JD002",
        "title": "Machine Learning Engineer",
        "description": """
        Build, evaluate, and deploy machine learning models. Experience with
        Python, TensorFlow, PyTorch, Scikit-learn, model optimization,
        and production ML systems is required.
        """,
        "required_skills": [
            "Python",
            "TensorFlow",
            "PyTorch",
            "Scikit-learn",
            "Machine Learning",
            "Model Deployment",
        ],
    },
    {
        "job_id": "JD003",
        "title": "Data Analyst",
        "description": """
        Analyze business data using SQL, Excel, Python, Pandas, and Power BI.
        Create dashboards, perform exploratory data analysis, and communicate
        actionable insights.
        """,
        "required_skills": [
            "SQL",
            "Excel",
            "Python",
            "Pandas",
            "Power BI",
            "Data Visualization",
        ],
    },
    {
        "job_id": "JD004",
        "title": "Frontend Developer",
        "description": """
        Develop responsive web applications using HTML, CSS, JavaScript,
        TypeScript, and React. Experience with modern frontend architecture,
        REST APIs, and UI design is preferred.
        """,
        "required_skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "TypeScript",
            "React",
            "REST API",
        ],
    },
    {
        "job_id": "JD005",
        "title": "Backend Python Developer",
        "description": """
        Design and build scalable backend APIs and microservices using Python,
        FastAPI, RESTful architecture, MongoDB, PostgreSQL, Docker, and
        authentication security best practices.
        """,
        "required_skills": [
            "Python",
            "FastAPI",
            "REST API",
            "MongoDB",
            "PostgreSQL",
            "Docker",
        ],
    },
    {
        "job_id": "JD006",
        "title": "Full-Stack Developer",
        "description": """
        Build end-to-end web applications using React, Node.js, TypeScript,
        JavaScript, FastAPI or Express, and MongoDB or SQL databases.
        Experience with API integration and deployment is required.
        """,
        "required_skills": [
            "React",
            "Node.js",
            "TypeScript",
            "JavaScript",
            "MongoDB",
            "REST API",
        ],
    },
    {
        "job_id": "JD007",
        "title": "NLP & Generative AI Engineer",
        "description": """
        Develop natural language processing pipelines, text classification,
        semantic search with sentence embeddings, prompt engineering, and
        LLM-powered applications using Python, Hugging Face, and PyTorch.
        """,
        "required_skills": [
            "Python",
            "NLP",
            "Hugging Face",
            "PyTorch",
            "Embeddings",
            "LLM",
        ],
    },
    {
        "job_id": "JD008",
        "title": "Computer Vision Engineer",
        "description": """
        Build and evaluate object detection and image segmentation pipelines
        using Python, OpenCV, PyTorch, YOLO, dataset annotation QA, and
        model evaluation metrics such as IoU and mAP.
        """,
        "required_skills": [
            "Python",
            "OpenCV",
            "PyTorch",
            "YOLO",
            "Computer Vision",
            "Object Detection",
        ],
    },
]

JOB_DESCRIPTIONS: list[JobProfile] = [
    {
        **job,
        "description": " ".join(inspect.cleandoc(job["description"]).split()),
    }
    for job in RAW_JOB_DESCRIPTIONS
]