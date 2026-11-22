# from app.ml.semantics.semantic_matcher import match_jobs

# resume_text = """
# Python developer with experience in
# Pandas, NumPy, SQL, machine learning,
# data visualization and statistical analysis.
# """

# results = match_jobs(resume_text)

# for result in results:

#     print(
#         result["title"],
#         result["similarity_score"]
#     )


## test_job_analyzer.py

from app.services.job_matching.job_analyzer import (
    analyze_resume_against_job
)


resume = """
Python developer with knowledge of SQL,
Pandas, NumPy, machine learning and
data visualization.

Projects include customer churn prediction
and a classification model using
Scikit-learn.
"""

job_description = """
We are hiring a Data Scientist.

Required skills:
Python, SQL, Pandas, Machine Learning,
Scikit-learn, TensorFlow, Docker and AWS.

Responsibilities include building predictive
models and analyzing business data.
"""

result = analyze_resume_against_job(
    resume,
    job_description
)

print(result)