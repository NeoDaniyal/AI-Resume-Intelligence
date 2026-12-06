from app.services.resume_builder.llm_service import generate_with_llm
from app.services.resume_editor.prompt_templates import (
    SYSTEM_PROMPT,
    build_rewrite_prompt,
)
from app.services.resume_editor.validators import validate_rewrite
from app.services.resume_editor.schemas import (
    ResumeRewriteRequest,
    ResumeRewriteResponse,
)


async def rewrite_resume_content(
    request: ResumeRewriteRequest,
) -> ResumeRewriteResponse:
    cleaned_text = request.text.strip()
    if not cleaned_text:
        raise ValueError("Resume text to rewrite cannot be blank.")

    if request.style == "job_tailored" and not (
        request.job_description and request.job_description.strip()
    ):
        raise ValueError(
            "A job_description is required when using the 'job_tailored' rewrite style."
        )

    user_prompt = build_rewrite_prompt(
        text=cleaned_text,
        style=request.style,
        section=request.section,
        target_role=request.target_role,
        job_description=request.job_description,
        number_of_variants=request.number_of_variants,
    )

    result = await generate_with_llm(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        temperature=0.25,
        num_predict=1200 + (request.number_of_variants * 350),
    )

    validated_result = validate_rewrite(
        original_text=cleaned_text,
        result=result,
        style=request.style,
        expected_variants=request.number_of_variants,
    )
    return validated_result