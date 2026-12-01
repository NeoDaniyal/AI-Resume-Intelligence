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

# from app.services.job_matching.job_analyzer import (
#     analyze_resume_against_job
# )


# resume = """
# Python developer with knowledge of SQL,
# Pandas, NumPy, machine learning and
# data visualization.

# Projects include customer churn prediction
# and a classification model using
# Scikit-learn.
# """

# job_description = """
# We are hiring a Data Scientist.

# Required skills:
# Python, SQL, Pandas, Machine Learning,
# Scikit-learn, TensorFlow, Docker and AWS.

# Responsibilities include building predictive
# models and analyzing business data.
# """

# result = analyze_resume_against_job(
#     resume,
#     job_description
# )

# print(result)


import fitz  # PyMuPDF
from pathlib import Path
from app.services.resume_pdf.schemas import (
    ResumePDFRequest,
    PDFPersonalInfo,
    PDFEducation,
    PDFExperience,
    PDFProject,
)
from app.services.resume_pdf.pdf_generator import generate_resume_pdf

SAMPLE_PAYLOAD = ResumePDFRequest(
    personal_info=PDFPersonalInfo(
        full_name="Alex Johnson",
        email="alex@example.com",
        phone="+91 9876543210",
        location="Pune, India",
        linkedin="linkedin.com/in/alexjohnson",
        github="github.com/alexjohnson",
    ),
    professional_summary=(
        "Computer Science graduate with experience in Python, "
        "machine learning, data analysis and NLP projects."
    ),
    skills=[
        "Python",
        "NumPy",
        "Pandas",
        "Scikit-learn",
        "SQL",
        "Machine Learning",
        "NLP",
    ],
    experience=[
        PDFExperience(
            job_title="Data Science Intern",
            company="Example Company",
            start_date="June 2025",
            end_date="August 2025",
            responsibilities=[
                "Analyzed datasets using Python and Pandas.",
                "Developed machine learning models for classification tasks.",
                "Performed data preprocessing and feature engineering.",
            ],
        )
    ],
    projects=[
        PDFProject(
            name="Fake News Detection",
            technologies=["Python", "Scikit-learn", "TF-IDF", "Logistic Regression"],
            description="Developed a machine learning pipeline for fake news classification.",
            achievements=[
                "Implemented text preprocessing and TF-IDF feature extraction.",
                "Compared classification models.",
            ],
        )
    ],
    education=[
        PDFEducation(
            degree="Bachelor of Computer Applications",
            institution="ABC University",
            start_date="2023",
            end_date="2026",
            grade="8.5 CGPA",
        )
    ],
    certifications=["Python Programming Certification"],
    achievements=["Completed multiple machine learning projects."],
    target_role="Data Scientist",
)

EXPECTED_SECTION_ORDER = [
    "ALEX JOHNSON",
    "PROFESSIONAL SUMMARY",
    "SKILLS",
    "EXPERIENCE",
    "PROJECTS",
    "EDUCATION",
    "CERTIFICATIONS",
    "ACHIEVEMENTS",
]


def verify_template(template_name: str, output_dir: Path) -> None:
    request_data = SAMPLE_PAYLOAD.model_copy(update={"template": template_name})
    pdf_buffer = generate_resume_pdf(request_data)

    pdf_bytes = pdf_buffer.getvalue()
    out_file = output_dir / f"resume_{template_name}.pdf"
    out_file.write_bytes(pdf_bytes)

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    full_text = "\n".join(page.get_text("text") for page in doc)
    upper_text = full_text.upper()

    print(f"\n=== Template: {template_name.upper()} ({len(doc)} page(s)) ===")
    print(f"Saved to: {out_file}")
    print(f"Selectable characters extracted: {len(full_text.strip())}")

    # Verify section reading order for ATS parsers
    positions = []
    missing = []
    for section in EXPECTED_SECTION_ORDER:
        idx = upper_text.find(section)
        if idx == -1:
            missing.append(section)
        else:
            positions.append((idx, section))

    if missing:
        print(f"[FAIL] Missing sections: {missing}")
    else:
        ordered = [sec for _, sec in sorted(positions)]
        if ordered == EXPECTED_SECTION_ORDER:
            print("[PASS] Section order matches ATS single-column reading order.")
        else:
            print(f"[FAIL] Out-of-order sections: {ordered}")

    # Verify date text wasn't garbled by Table layout
    assert "June 2025 - August 2025" in full_text, "Experience date range missing!"
    assert "2023 - 2026" in full_text, "Education date range missing!"
    print("[PASS] Split-row right-aligned dates extracted cleanly.")


if __name__ == "__main__":
    output_folder = Path("test_outputs")
    output_folder.mkdir(exist_ok=True)

    for tmpl in ("classic", "modern", "compact"):
        verify_template(tmpl, output_folder)