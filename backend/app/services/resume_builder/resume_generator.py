from app.services.resume_builder.prompt_templates import (
    build_resume_prompt,
    SYSTEM_PROMPT,
)
from app.services.resume_builder.llm_service import generate_with_llm
from app.services.resume_builder.validators import validate_generated_resume


async def generate_resume(resume_data: dict) -> dict:
    if not isinstance(resume_data, dict) or not resume_data:
        raise ValueError("Resume input data cannot be empty.")

    target_role = (resume_data.get("target_role") or "Target Professional Role").strip()
    normalized_input = {**resume_data, "target_role": target_role}

    prompt = build_resume_prompt(normalized_input)
    generated_content = await generate_with_llm(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=prompt,
        temperature=0.35,
        num_predict=2500,
    )
    validated_content = validate_generated_resume(
        generated=generated_content,
        original=normalized_input,
    )

    # Assemble a complete payload ready for ResumeBuilder state & /resume-pdf/export
    pdf_ready_resume = {
        "personal_info": normalized_input.get("personal_info", {}),
        "professional_summary": validated_content.get("professional_summary", ""),
        "education": normalized_input.get("education", []),
        "experience": [
            {
                "job_title": exp.get("job_title", ""),
                "company": exp.get("company", ""),
                "start_date": exp.get("start_date"),
                "end_date": exp.get("end_date"),
                "responsibilities": exp.get("description", []),
            }
            for exp in validated_content.get("experience", [])
        ],
        "projects": [
            {
                "name": proj.get("name", ""),
                "technologies": proj.get("technologies", []),
                "description": proj.get("description", ""),
                "achievements": proj.get("bullet_points", []),
            }
            for proj in validated_content.get("projects", [])
        ],
        "skills": validated_content.get("skills", normalized_input.get("skills", [])),
        "certifications": normalized_input.get("certifications", []),
        "achievements": normalized_input.get("achievements", []),
        "target_role": target_role,
    }

    return {
        "status": "success",
        "target_role": target_role,
        "resume": validated_content,
        "pdf_ready_resume": pdf_ready_resume,
    }